"""Optional real Groq comparison; run with your own .env key; no results invented."""
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from advisor import ask_groq, validate_analysis, MODEL
from energy import read_csv, facts

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")
key = os.getenv("GROQ_API_KEY")
if not key:
    raise SystemExit("Set GROQ_API_KEY in .env before running this optional live retest.")
df = read_csv(ROOT / "data/energy_usage.csv")
evidence = facts(df[(df.house_id == "H001") & (df.date.dt.strftime("%Y-%m") == "2026-05")])
print("Evidence:", json.dumps(evidence, indent=2))
model = os.getenv("GROQ_MODEL") or MODEL
print("Model:", model)
for prompt in ("analysis_prompt_v1.txt", "analysis_prompt.txt"):
    print("\nPrompt:", prompt)
    try:
        result = ask_groq(key, prompt, evidence, model)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        try:
            validate_analysis(result, evidence)
            print("Contract: PASS. Review factual grounding and tip relevance manually.")
        except ValueError as exc:
            print("Contract: FAIL —", exc)
    except Exception as exc:
        print("NOT EVALUATED — API/response error:", type(exc).__name__)
print("\nCopy both outcomes to test-log.md and honestly record whether the change helped. A contract pass alone does not prove factual accuracy.")
