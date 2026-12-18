# AI-28 test log

**Executed:** 18 December 2026, Python 3.12.16, pandas 2.2.3, Streamlit 1.68.0, Groq SDK 0.37.1; local synthetic data; no real API key supplied.

Command: `python -m unittest discover -s tests -v`

| # | Test | Expected result | Actual |
|---:|---|---|---|
| 1 | Sample CSV | 184 rows, two anonymous households | PASS |
| 2 | Empty CSV | Reject | PASS |
| 3 | Missing columns | Clear validation error | PASS |
| 4 | Invalid numeric | Reject | PASS |
| 5 | Negative usage | Reject | PASS |
| 6 | Duplicate household/date | Reject | PASS |
| 7 | Zero day | Count zero usage; bill(0)=0 | PASS |
| 8 | Tariff boundaries | Correct at 100,101,200,201,400,401 units | PASS |
| 9 | Cross-slab month | 250 kWh = ₹900; 150 = ₹400 | PASS |
| 10 | Aggregation/peaks | Totals agree; correct high day | PASS |
| 11 | 50% what-if | 120→60 kWh, ₹280→₹120 | PASS |
| 12 | AC reduction cap | 116.4 kWh projected; ₹14.40 saving | PASS |
| 13 | Invalid scenario fields and bounds | All rejected | PASS |
| 14 | All-zero month | No peaks; zero savings; valid local advice | PASS |
| 15 | Missing AI tips | Reject | PASS |
| 16 | AI monetary output | Reject | PASS |
| 17 | Before/after prompt fixtures | V1 rejected; V2 accepted | PASS (mocked) |
| 18 | Empty Groq response | Reject | PASS (mocked) |
| 19 | Groq what-if JSON | 20% parameter accepted | PASS (mocked) |
| 20 | Streamlit sample and slider | No exceptions; change accepted | PASS |
| 21 | Switch household/month | No exceptions; new month rendered | PASS |

Initial automated run: 20 passed, 1 error due to the test selecting the wrong widget (global selectbox index instead of sidebar selectbox). Corrected the test locator and updated deprecated width arguments in the app. Final full retest: **21/21 passed**.

## Prompt change and retest

Original: generic instruction to explain usage and give five tips in JSON. Revised: explicit keys, exactly five distinct tips, individual evidence category per tip, no computations or money, avoid unsupported claims and distinguish associations from causes.

Same aggregate evidence used in both mocked calls. Baseline fixture contained five duplicate generic strings: validator rejected the schema. Revised fixture used five distinct evidence-linked actions: validator accepted it. These are controlled synthetic fixtures, not live model outputs. The experiment demonstrates the improved output contract and rejection behavior; it **cannot establish whether Groq actually improves**.

Live evaluation pending: run `python retest_live.py` with your private key. Save both actual outputs, review the five tips for evidence relevance, note unsupported claims, and report whether improved prompt performed better. Also test the deployed app with the sample and both what-if modes.

## Actual final test run

```text
test_offline_dashboard (test_app.AppTests.test_offline_dashboard) ... 2026-12-18 16:33:45.403 WARNING streamlit.runtime.scriptrunner_utils.script_run_context: Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
ok
test_switch_household_and_month (test_app.AppTests.test_switch_household_and_month) ... 2026-12-18 16:33:46.135 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
ok
test_aggregates_peaks (test_energy.EnergyTests.test_aggregates_peaks) ... ok
test_ai_money_rejected (test_energy.EnergyTests.test_ai_money_rejected) ... ok
test_all_zero (test_energy.EnergyTests.test_all_zero) ... ok
test_bad_numeric (test_energy.EnergyTests.test_bad_numeric) ... ok
test_cross_slab_month (test_energy.EnergyTests.test_cross_slab_month) ... ok
test_duplicates (test_energy.EnergyTests.test_duplicates) ... ok
test_empty (test_energy.EnergyTests.test_empty) ... ok
test_groq_empty (test_energy.EnergyTests.test_groq_empty) ... ok
test_groq_whatif_mock (test_energy.EnergyTests.test_groq_whatif_mock) ... ok
test_invalid_json_fields (test_energy.EnergyTests.test_invalid_json_fields) ... ok
test_missing_ai_tip (test_energy.EnergyTests.test_missing_ai_tip) ... ok
test_negative (test_energy.EnergyTests.test_negative) ... ok
test_prompt_retest_mocked (test_energy.EnergyTests.test_prompt_retest_mocked) ... ok
test_sample_rows (test_energy.EnergyTests.test_sample_rows) ... ok
test_slab_boundaries (test_energy.EnergyTests.test_slab_boundaries) ... ok
test_whatif_ac_cap (test_energy.EnergyTests.test_whatif_ac_cap) ... ok
test_whatif_percentage (test_energy.EnergyTests.test_whatif_percentage) ... ok
test_wrong_columns (test_energy.EnergyTests.test_wrong_columns) ... ok
test_zero_day (test_energy.EnergyTests.test_zero_day) ... ok
Ran 21 tests in 1.376s
OK
```
