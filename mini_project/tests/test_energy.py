import io
import json
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

import pandas as pd
from energy import read_csv, validate, aggregates, facts, bill, scenario
from advisor import validate_scenario, validate_analysis, offline_analysis, ask_groq, PROMPTS

ROOT = Path(__file__).resolve().parents[1]
def sample():
    return pd.DataFrame([["2026-05-01","H1",0,0,2,30],
                         ["2026-05-02","H1",120,3,2,35]],
                        columns=["date","house_id","kwh_used","ac_hours","occupants","avg_temp_c"])

class EnergyTests(unittest.TestCase):
    def test_sample_rows(self):
        df = read_csv(ROOT / "data/energy_usage.csv")
        self.assertEqual(len(df), 184)
        self.assertEqual(df.house_id.nunique(), 2)

    def test_empty(self):
        with self.assertRaises(ValueError):
            read_csv(io.StringIO(""))

    def test_wrong_columns(self):
        with self.assertRaisesRegex(ValueError, "Missing columns"):
            read_csv(io.StringIO("date,usage\n2026-01-01,10"))

    def test_bad_numeric(self):
        df = sample()
        df["kwh_used"] = ["bad", "10"]
        with self.assertRaisesRegex(ValueError, "Invalid numeric"):
            validate(df)

    def test_negative(self):
        df = sample()
        df.loc[0, "kwh_used"] = -1
        with self.assertRaises(ValueError):
            validate(df)

    def test_duplicates(self):
        df = sample()
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate(pd.concat([df, df]))

    def test_zero_day(self):
        df = validate(sample())
        self.assertEqual(facts(df)["usage"]["zero_days"], 1)
        self.assertEqual(bill(0), 0)

    def test_slab_boundaries(self):
        for units, expected in [(100,200),(101,204),(200,600),(201,606),(400,1800),(401,1808)]:
            with self.subTest(units=units):
                self.assertEqual(bill(units), expected)

    def test_cross_slab_month(self):
        self.assertEqual(bill(250), 900)
        self.assertEqual(bill(150), 400)

    def test_aggregates_peaks(self):
        daily, weekly, monthly = aggregates(validate(sample()))
        self.assertEqual(daily.kwh_used.sum(), 120)
        self.assertEqual(weekly.kwh_used.sum(), 120)
        self.assertEqual(monthly.kwh_used.sum(), 120)
        self.assertEqual(daily[daily.peak].kwh_used.tolist(), [120])

    def test_whatif_percentage(self):
        res = scenario(validate(sample()), {"type":"usage_reduction","percent":50})
        self.assertEqual(res["projected_kwh"], 60)
        self.assertEqual(res["current_bill"], 280)
        self.assertEqual(res["projected_bill"], 120)
        self.assertEqual(res["savings"], 160)

    def test_whatif_ac_cap(self):
        res = scenario(validate(sample()), {"type":"ac_reduction","hours_per_day":24})
        self.assertAlmostEqual(res["projected_kwh"], 116.4)
        self.assertEqual(res["savings"], 14.4)

    def test_invalid_json_fields(self):
        for bad in [{"type":"usage_reduction","percent":101},{"type":"usage_reduction","percent":True},
                    {"type":"ac_reduction","hours_per_day":-1},{"type":"usage_reduction","percent":10,"bill":4},
                    {"type":"unsupported"}]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate_scenario(bad)

    def test_all_zero(self):
        df = validate(sample().iloc[:1])
        e = facts(df)
        self.assertEqual(e["peaks"], [])
        self.assertIsNone(e["ac"]["correlation"])
        self.assertEqual(scenario(df, {"type":"usage_reduction","percent":100})["savings"], 0)
        validate_analysis(offline_analysis(e), e)

    def test_missing_ai_tip(self):
        e = facts(validate(sample()))
        with self.assertRaises(ValueError):
            validate_analysis({"summary":"test","tips":[]}, e)

    def test_ai_money_rejected(self):
        e = facts(validate(sample()))
        result = offline_analysis(e)
        result["summary"] = "Save ₹100"
        with self.assertRaisesRegex(ValueError, "monetary"):
            validate_analysis(result, e)

    def test_prompt_retest_mocked(self):
        # Same evidence; two explicitly synthetic response fixtures, not real LLM outputs.
        e = facts(validate(sample()))
        v1 = {"summary":"Usage varies.", "tips":["Use less energy"] * 5}
        v2 = offline_analysis(e)
        for prompt, fixture, passes in [("analysis_prompt_v1.txt",v1,False),("analysis_prompt.txt",v2,True)]:
            with self.subTest(prompt=prompt), patch("groq.Groq") as mocked:
                response = MagicMock()
                response.choices[0].message.content = json.dumps(fixture)
                mocked.return_value.chat.completions.create.return_value = response
                actual = ask_groq("dummy-test-key", prompt, e)
                sent = mocked.return_value.chat.completions.create.call_args.kwargs
                self.assertEqual(sent["messages"][0]["content"], (PROMPTS / prompt).read_text())
                self.assertEqual(json.loads(sent["messages"][1]["content"]), e)
                self.assertNotIn("house_id", sent["messages"][1]["content"])
                if passes:
                    self.assertEqual(validate_analysis(actual,e), v2)
                else:
                    with self.assertRaises(ValueError):
                        validate_analysis(actual,e)

    def test_groq_empty(self):
        with patch("groq.Groq") as mocked:
            response = MagicMock()
            response.choices[0].message.content = None
            mocked.return_value.chat.completions.create.return_value = response
            with self.assertRaisesRegex(ValueError, "empty"):
                ask_groq("dummy-test-key", "what_if_prompt.txt", {"question":"reduce 20%"})

    def test_groq_whatif_mock(self):
        with patch("groq.Groq") as mocked:
            response = MagicMock()
            response.choices[0].message.content = '{"type":"usage_reduction","percent":20}'
            mocked.return_value.chat.completions.create.return_value = response
            actual = ask_groq("dummy-test-key", "what_if_prompt.txt", {"question":"reduce 20%"})
            self.assertEqual(validate_scenario(actual)["percent"], 20)

if __name__ == "__main__":
    unittest.main()
