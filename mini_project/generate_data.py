"""Produce reproducible anonymous synthetic daily readings."""
from pathlib import Path
import random
import pandas as pd

def generate():
    rng = random.Random(28)
    rows = []
    for house, occupants in [("H001", 4), ("H002", 2)]:
        for i, day in enumerate(pd.date_range("2026-03-01", "2026-05-31")):
            temp = round(28 + i * 0.075 + rng.uniform(-2, 2), 1)
            ac = round(max(0, (temp - 27) * 0.75 + rng.uniform(-0.5, 0.5)), 1)
            kwh = round(max(0, 3 + occupants * 0.9 + ac * 1.2 + (1.5 if day.dayofweek >= 5 else 0) + rng.uniform(-1, 1)), 2)
            if i == 0 and house == "H002":
                kwh, ac = 0, 0
            rows.append([day.date(), house, kwh, ac, occupants, temp])
    pd.DataFrame(rows, columns=["date","house_id","kwh_used","ac_hours","occupants","avg_temp_c"]).to_csv(Path(__file__).parent / "data/energy_usage.csv", index=False)

if __name__ == "__main__":
    generate()
