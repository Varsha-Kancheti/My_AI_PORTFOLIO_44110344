"""Groq adapter and strict input/output contracts. No AI-derived billing."""
import json
import math
import re
from pathlib import Path

PROMPTS = Path(__file__).parent / "prompts"
MODEL = "llama-3.3-70b-versatile"
EVIDENCE = {"usage", "peaks", "ac", "temperature", "occupancy"}

def validate_scenario(data):
    if not isinstance(data, dict):
        raise ValueError("Scenario must be a JSON object.")
    kind = data.get("type")
    if kind == "usage_reduction":
        field, limit = "percent", 100
    elif kind == "ac_reduction":
        field, limit = "hours_per_day", 24
    else:
        raise ValueError("Unsupported scenario. Ask for a usage percentage or AC hours reduction.")
    if set(data) != {"type", field}:
        raise ValueError("Unexpected or missing scenario fields.")
    x = data[field]
    if type(x) not in (int, float) or not math.isfinite(x) or not 0 <= x <= limit:
        raise ValueError("Scenario amount is outside the allowed range.")
    return data

def validate_analysis(data, evidence):
    if not isinstance(data, dict) or set(data) != {"summary", "tips"}:
        raise ValueError("Expected summary and tips.")
    if not isinstance(data["summary"], str) or not data["summary"].strip():
        raise ValueError("Missing summary.")
    tips = data["tips"]
    if not isinstance(tips, list) or len(tips) != 5:
        raise ValueError("Expected exactly five tips.")
    texts = [data["summary"]]
    for tip in tips:
        if not isinstance(tip, dict) or set(tip) != {"evidence", "action"} or tip["evidence"] not in EVIDENCE:
            raise ValueError("Each tip must name a valid evidence category.")
        if tip["evidence"] == "peaks" and not evidence["peaks"]:
            raise ValueError("Peak evidence is absent.")
        if not isinstance(tip["action"], str) or not tip["action"].strip():
            raise ValueError("Missing advice.")
        texts.append(tip["action"])
    if len(set(t.strip().lower() for t in texts[1:])) != 5:
        raise ValueError("Tips must be distinct.")
    if any(re.search(r"₹|\$|\b(?:INR|rupees?|dollars?|Rs\.?|paise)\b", t, re.I) for t in texts):
        raise ValueError("AI advice must not contain monetary figures.")
    return data

def ask_groq(key, prompt, payload, model=MODEL):
    from groq import Groq
    client = Groq(api_key=key, timeout=25.0, max_retries=1)
    response = client.chat.completions.create(
        model=model, temperature=0.2, max_completion_tokens=1200,
        response_format={"type": "json_object"},
        messages=[{"role": "system", "content": (PROMPTS / prompt).read_text(encoding="utf-8")},
                  {"role": "user", "content": json.dumps(payload, allow_nan=False)}])
    content = response.choices[0].message.content
    if not content:
        raise ValueError("AI returned an empty response.")
    return json.loads(content)

def offline_analysis(e):
    u, a, t, o = e["usage"], e["ac"], e["temperature"], e["occupancy"]
    peak = "peaks" if e["peaks"] else "usage"
    summary = f"Recorded {u['total_kwh']:g} kWh over {u['days']} days. Mean AC use was {a['mean_hours']:g} hours per day."
    if a["correlation"] is not None and a["correlation"] >= 0.5:
        summary += " Higher AC hours were associated with higher usage; this does not establish causation."
    return {"summary": summary, "tips": [
        {"evidence": peak, "action": "Review appliances used on the highest-use days." if e["peaks"] else "Check future readings for unusual usage."},
        {"evidence": "ac", "action": "Try a shorter AC session when comfortable; compare daily readings." if a["mean_hours"] > 0 else "Keep monitoring cooling usage as weather changes."},
        {"evidence": "temperature", "action": "Use shade and curtains on hot days to reduce indoor heat." if t["mean_c"] >= 25 else "Track how temperature changes affect consumption."},
        {"evidence": "occupancy", "action": "Coordinate appliance use with household members and switch off unused devices." if o["mean_people"] > 0 else "Check standby loads when the home is unoccupied."},
        {"evidence": "usage", "action": "Compare weekly readings after changing one habit; keep zero-use readings for accuracy."}
    ]}
