"""Streamlit dashboard for T.I.M.E. AI-28."""
import hashlib
import os
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from energy import read_csv, aggregates, facts, bill, scenario, SLABS
from advisor import MODEL, ask_groq, validate_analysis, validate_scenario, offline_analysis

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")
st.set_page_config(page_title="Household Energy Usage Advisor", page_icon="⚡", layout="wide")

def setting(name, default=""):
    try:
        return st.secrets.get(name, os.getenv(name, default))
    except (FileNotFoundError, KeyError):
        return os.getenv(name, default)

key = setting("GROQ_API_KEY")
model = setting("GROQ_MODEL", MODEL)

st.title("⚡ Household Energy Usage Advisor")
st.caption("T.I.M.E. Placement Training • AI-28 | Understand usage, explore savings")
with st.sidebar:
    st.header("Data source")
    upload = st.file_uploader("Upload daily readings (CSV)", type=["csv"])
    st.download_button("Download sample CSV", (ROOT / "data/energy_usage.csv").read_bytes(),
                       "energy_usage.csv", "text/csv")
    st.caption("Use synthetic or anonymised readings only. One row per household and date.")
    st.divider()
    st.markdown("**AI connection**")
    st.write("Groq configured" if key else "Offline mode — no API key")
    st.caption(model)
    st.caption("Only aggregate statistics and your what-if question are sent to Groq, on request.")
try:
    df = read_csv(upload if upload is not None else ROOT / "data/energy_usage.csv")
except ValueError as exc:
    st.error(str(exc))
    st.stop()

with st.sidebar:
    household = st.selectbox("Household", sorted(df.house_id.unique()))
    period_df = df[df.house_id == household]
    months = sorted(period_df.date.dt.strftime("%Y-%m").unique(), reverse=True)
    month = st.selectbox("Billing month", months)
    st.divider()
    st.markdown("**Sample monthly tariff**")
    st.table(pd.DataFrame({"Units (kWh)": ["0–100", "101–200", "201–400", "Above 400"],
                           "₹ / kWh": [rate for _, rate in SLABS]}))
    st.caption("Illustrative progressive rates; not an official utility tariff. No taxes or fixed charges.")

selected = period_df[period_df.date.dt.strftime("%Y-%m") == month]
if selected.empty:
    st.warning("No readings in the selected period.")
    st.stop()
data_id = hashlib.sha256(selected.to_csv(index=False).encode()).hexdigest()
daily, weekly, monthly = aggregates(period_df)
evidence = facts(selected)
units = float(selected.kwh_used.sum())
amount = bill(units)
expected_days = pd.Period(month).days_in_month
coverage = len(selected)
st.subheader(f"Energy overview · {month}")
if upload is None:
    st.info("Showing the included synthetic demo dataset. Upload a CSV to analyse your own anonymised readings.")
if coverage < expected_days:
    st.warning(f"Partial month: {coverage} of {expected_days} days recorded. Bill is for recorded usage only, not a full-month forecast.")
a,b,c,d = st.columns(4)
a.metric("Recorded usage", f"{units:,.2f} kWh")
b.metric("Sample bill", f"₹{amount:,.2f}")
c.metric("Daily average", f"{selected.kwh_used.mean():.2f} kWh")
d.metric("Peak daily usage", f"{selected.kwh_used.max():.2f} kWh")

overview, insights, whatif, raw = st.tabs(["Usage trends", "AI insights", "What-if calculator", "Data preview"])
with overview:
    frequency = st.radio("View", ["Daily", "Weekly", "Monthly"], horizontal=True)
    if frequency == "Daily":
        chart_df = daily[daily.date.dt.strftime("%Y-%m") == month].copy()
        # Highlight the selected month peaks, not peaks from other months.
        chart_df, _, _ = aggregates(selected)
        base = alt.Chart(chart_df).encode(x=alt.X("date:T", title="Date"),
            y=alt.Y("kwh_used:Q", title="Energy (kWh)"), tooltip=["date:T", "kwh_used:Q"])
        chart = base.mark_line(color="#0D9488", point=True) + base.transform_filter(
            alt.datum.peak == True).mark_point(color="#E06B34", size=120, filled=True)
        st.caption("Orange dots mark up to three highest-use days (ties included).")
    else:
        chart_df = weekly if frequency == "Weekly" else monthly
        chart = alt.Chart(chart_df).mark_bar(color="#0D9488").encode(
            x=alt.X("date:T", title="Week ending Sunday" if frequency == "Weekly" else "Month"),
            y=alt.Y("kwh_used:Q", title="Energy (kWh)"), tooltip=["date:T", "kwh_used:Q"])
        st.caption("Full household history; missing readings are not estimated.")
    st.altair_chart(chart.properties(height=340), width="stretch")
    st.markdown("**Peak days in selected month**")
    if evidence["peaks"]:
        st.dataframe(pd.DataFrame(evidence["peaks"]), hide_index=True, width="stretch")
    else:
        st.info("No positive usage peaks in this month.")
    st.markdown("**Monthly bill history — sample tariff**")
    history = monthly.assign(sample_bill_inr=monthly.kwh_used.map(bill))
    st.dataframe(history, hide_index=True, width="stretch")

with insights:
    st.subheader("Usage patterns & five saving tips")
    st.caption("Groq receives only the aggregate evidence below. Associations are not proof of cause.")
    with st.expander("View evidence sent to AI"):
        st.json(evidence)
    if st.button("Generate Groq insights", disabled=not bool(key), type="primary"):
        with st.spinner("Generating insights…"):
            try:
                result = validate_analysis(ask_groq(key, "analysis_prompt.txt", evidence, model), evidence)
                st.session_state["ai_result"] = (data_id, result)
            except Exception:
                st.session_state.pop("ai_result", None)
                st.error("Groq request failed or returned invalid advice. Check your key/model and retry. Local tips remain available.")
    saved = st.session_state.get("ai_result")
    if saved and saved[0] == data_id:
        result = saved[1]
        st.caption("Groq-generated advice • review before acting")
    else:
        result = offline_analysis(evidence)
        st.caption("Local rule-based preview (not generated by Groq).")
    st.write(result["summary"])
    for i, tip in enumerate(result["tips"], 1):
        st.markdown(f"**{i}. {tip['evidence'].capitalize()}**")
        st.write(tip["action"])

with whatif:
    st.subheader("Compare a change in energy use")
    st.caption("All bill calculations use the Python slab tariff, never the AI.")
    mode = st.radio("Scenario input", ["Manual", "Ask Groq"], horizontal=True)
    params = None
    if mode == "Manual":
        kind = st.selectbox("Change", ["Reduce total usage (%)", "Reduce AC hours per day"])
        if kind.startswith("Reduce total"):
            p = st.slider("Reduction (%)", 0, 100, 15)
            params = {"type": "usage_reduction", "percent": p}
        else:
            h = st.slider("Fewer AC hours/day", 0.0, 24.0, 1.0, step=0.5)
            params = {"type": "ac_reduction", "hours_per_day": h}
    else:
        question = st.text_input("What if I reduce my AC use by 1 hour per day?", max_chars=300)
        if st.button("Interpret question with Groq", disabled=not bool(key) or not question.strip(), type="primary"):
            try:
                with st.spinner("Interpreting scenario…"):
                    parsed = validate_scenario(ask_groq(key, "what_if_prompt.txt", {"question": question}, model))
                st.session_state["scenario"] = (data_id, question, parsed)
            except Exception:
                st.session_state.pop("scenario", None)
                st.error("Could not interpret the scenario. Ask for a percentage or fewer AC hours per day, or use manual mode.")
        saved = st.session_state.get("scenario")
        if saved and saved[:2] == (data_id, question):
            params = saved[2]
            st.info("Review interpreted parameters before using the estimate.")
        if not key:
            st.warning("Configure a Groq API key to use natural-language scenarios. Manual mode works offline.")
    if params:
        st.json(params)
        res = scenario(selected, params)
        if params["type"] == "ac_reduction":
            st.warning("Assumption: 1.2 kWh saved per AC hour reduced, capped by each day's actual usage and AC time. Not a measured appliance load.")
        x,y,z = st.columns(3)
        x.metric("Current sample bill", f"₹{res['current_bill']:,.2f}")
        y.metric("Projected sample bill", f"₹{res['projected_bill']:,.2f}")
        z.metric("Estimated saving", f"₹{res['savings']:,.2f}")
        comparison = pd.DataFrame({"Scenario":["Current", "Projected"],
                                   "kWh":[res["current_kwh"],res["projected_kwh"]]})
        st.altair_chart(alt.Chart(comparison).mark_bar(color="#0D9488").encode(
            x="Scenario:N", y="kWh:Q", tooltip=["Scenario","kWh"]).properties(height=220), width="stretch")
        st.caption("Hypothetical estimate for the same recorded dates, not a guaranteed saving.")

with raw:
    st.subheader("Validated CSV")
    st.dataframe(df, hide_index=True, width="stretch")
    st.caption(f"{len(df)} records • {df.house_id.nunique()} household IDs")
    st.download_button("Download selected month", selected.to_csv(index=False), "selected_month.csv", "text/csv")
st.divider()
st.caption("Educational estimates only • Synthetic sample data • Developed for AI-28")
