"""Deterministic data validation, analytics and sample progressive tariff."""
import math
import pandas as pd

COLUMNS = ["date", "house_id", "kwh_used", "ac_hours", "occupants", "avg_temp_c"]
# Illustrative monthly marginal rates, not official electricity prices.
SLABS = [(100, 2.0), (100, 4.0), (200, 6.0), (math.inf, 8.0)]

def validate(df):
    if df.empty:
        raise ValueError("CSV is empty. Add at least one daily reading.")
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
    df = df[COLUMNS].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.normalize()
    if df["date"].isna().any():
        raise ValueError("Invalid or missing date.")
    if df["house_id"].isna().any() or df["house_id"].astype(str).str.strip().eq("").any():
        raise ValueError("Missing household ID.")
    df["house_id"] = df["house_id"].astype(str).str.strip()
    for col in COLUMNS[2:]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        if df[col].isna().any() or not df[col].map(math.isfinite).all():
            raise ValueError("Invalid numeric value in " + col)
    if (df.kwh_used < 0).any() or not df.ac_hours.between(0, 24).all():
        raise ValueError("Usage cannot be negative; AC hours must be 0–24.")
    if (df.occupants < 0).any() or (df.occupants % 1 != 0).any():
        raise ValueError("Occupants must be nonnegative whole numbers.")
    if not df.avg_temp_c.between(-90, 65).all():
        raise ValueError("Temperature outside plausible outdoor range.")
    if df.duplicated(["date", "house_id"]).any():
        raise ValueError("Duplicate date and household. Provide one daily reading per household.")
    return df.sort_values(["house_id", "date"]).reset_index(drop=True)

def read_csv(source):
    try:
        return validate(pd.read_csv(source, dtype={"house_id": str}))
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeError) as exc:
        raise ValueError("Invalid or empty CSV. Check the format.") from exc

def bill(kwh):
    if not math.isfinite(kwh) or kwh < 0:
        raise ValueError("Usage must be finite and nonnegative.")
    remaining, total = float(kwh), 0.0
    for width, rate in SLABS:
        units = min(remaining, width)
        total += units * rate
        remaining -= units
        if remaining <= 0:
            break
    return round(total, 2)

def aggregates(df):
    daily = df.groupby("date", as_index=False).kwh_used.sum()
    daily["peak"] = daily.kwh_used.rank(method="min", ascending=False).le(3) & daily.kwh_used.gt(0)
    weekly = daily.groupby(pd.Grouper(key="date", freq="W-SUN")).kwh_used.sum().reset_index()
    monthly = daily.groupby(pd.Grouper(key="date", freq="MS")).kwh_used.sum().reset_index()
    return daily, weekly, monthly

def facts(df):
    """Only aggregate evidence; input must be a single household/month."""
    daily, _, _ = aggregates(df)
    peak = daily.loc[daily.peak].sort_values("kwh_used", ascending=False).head(3)
    def corr(col):
        value = df.kwh_used.corr(df[col]) if len(df) > 1 and df[col].nunique() > 1 and df.kwh_used.nunique() > 1 else float("nan")
        return round(float(value), 2) if math.isfinite(value) else None
    return {
        "usage": {"days": int(len(df)), "total_kwh": round(float(df.kwh_used.sum()), 2),
                  "mean_kwh": round(float(df.kwh_used.mean()), 2), "zero_days": int(df.kwh_used.eq(0).sum())},
        "peaks": [{"date": r.date.strftime("%Y-%m-%d"), "kwh": round(float(r.kwh_used), 2)} for r in peak.itertuples()],
        "ac": {"mean_hours": round(float(df.ac_hours.mean()), 2), "correlation": corr("ac_hours")},
        "temperature": {"mean_c": round(float(df.avg_temp_c.mean()), 2), "correlation": corr("avg_temp_c")},
        "occupancy": {"mean_people": round(float(df.occupants.mean()), 2), "correlation": corr("occupants")},
    }

def scenario(df, params):
    from advisor import validate_scenario
    p = validate_scenario(params)
    current = float(df.kwh_used.sum())
    if p["type"] == "usage_reduction":
        projected = current * (1 - p["percent"] / 100)
    else:
        # Hypothetical proxy, not a measured appliance load: max 1.2 kWh per AC hour.
        saved = (df.ac_hours.clip(upper=p["hours_per_day"]) * 1.2).clip(upper=df.kwh_used).sum()
        projected = max(0, current - float(saved))
    return {"current_kwh": current, "projected_kwh": projected,
            "current_bill": bill(current), "projected_bill": bill(projected),
            "savings": round(bill(current) - bill(projected), 2)}
