# ⚡ Household Energy Usage Advisor

**T.I.M.E. Generative AI mini-project AI-28 | Kancheti Varsha Vishnu Sai**

A Streamlit application that turns household electricity readings into usage charts, sample progressive-slab bill estimates, evidence-linked energy tips and what-if savings comparisons. Designed for the final-day AI class project.

## Quick start (Windows PowerShell)

1. Extract the ZIP and open its `Household-Energy-Usage-Advisor` folder in VS Code.
2. Open Terminal → New Terminal. Run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

3. Make a key at https://console.groq.com/keys and paste it privately into the new **.env** file; keep the model line unchanged unless your Groq account requires another JSON-capable chat model.

```dotenv
GROQ_API_KEY=your_actual_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

4. Run locally:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open http://localhost:8501 if your browser does not open automatically. No API key is needed for the included sample file, data charts, bills, local tips or manual scenarios; a valid key is required for AI buttons.

On Linux/macOS, use `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, `cp .env.example .env`, and `.venv/bin/python -m streamlit run app.py`.

## Dataset

`data/energy_usage.csv` contains **184 synthetic daily readings** (92 per household, March–May 2026), generated reproducibly using `generate_data.py` with seed 28. No real personal data. It includes a zero-usage day, variable AC use and a month with consumption above 400 kWh.

| Column | Meaning |
|---|---|
| date | Reading date (YYYY-MM-DD) |
| house_id | Anonymous household identifier |
| kwh_used | Daily energy consumption (kWh) |
| ac_hours | Daily AC usage hours (0–24) |
| occupants | Number of people (nonnegative integer) |
| avg_temp_c | Average outdoor temperature (°C) |

Upload your own anonymised CSV or use the sample by default. One row per household per day; duplicate meter readings are rejected. Select one household and billing month. Incomplete periods are clearly marked and billed only on recorded units.

## Demonstration

1. Open the app; choose H001 / 2026-05. Expected consumption is 407.61 kWh and sample bill ₹1,860.88.
2. Switch between daily, weekly and monthly charts. Daily orange markers indicate peak days. Preview and download data.
3. In AI Insights, inspect the aggregate evidence and generate five Groq tips, or view explicitly labelled local advice.
4. In What-if Calculator, try a manual reduction of 20%, or ask Groq: “What if I reduce my AC use by 1 hour per day?” Review the returned JSON and compare the two bills.
5. Upload a wrong-column or empty CSV to show validation.

## Sample slab tariff (not official)

| Monthly units | Marginal rate (₹/kWh) |
|---|---:|
| First 100 | 2 |
| Next 100 | 4 |
| Next 200 | 6 |
| Above 400 | 8 |

Example: 250 kWh costs (100 × 2) + (100 × 4) + (50 × 6) = ₹900. A reduction to 150 kWh costs ₹400, saving ₹500. No taxes, fixed charges, subsidies or utility-specific rules included. The same Python function calculates every current and projected bill for a single household and month.

## AI workflow and prompts

- Pandas validates, filters and aggregates the CSV. Only facts for the selected household/month (totals, means, correlations and up to three peak days) are sent to the model, not raw CSV rows or household IDs.
- Groq SDK uses model `llama-3.3-70b-versatile` by default and JSON object mode. `prompts/analysis_prompt.txt` requests a plain-language summary and exactly five distinct tips, each referencing an evidence category.
- `prompts/what_if_prompt.txt` translates a natural-language scenario into parameters only. Example: `{"type":"usage_reduction","percent":20}` or `{"type":"ac_reduction","hours_per_day":1}`.
- Python validates the JSON schema and bounds; malformed, unsupported and monetary outputs are rejected. Python computes projected kWh and recomputes the same slab tariff. The AC scenario assumes a proxy rate of 1.2 kWh per hour reduced, capped by each day's usage and AC hours. This is not a measured appliance rating.
- No AI bill amounts are accepted; missing key, API failures, invalid output and empty data are handled. Local rule-based advice does not use the LLM and is clearly labelled.
- Correlations do not establish causality. Tips are not guaranteed savings, and users should check relevance. The output validator checks structure, evidence category availability and monetary tokens, but cannot guarantee all generated statements are accurate; human review remains necessary.

## Tests and prompt improvement

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**21 actual automated tests passed** in Python 3.12 with Streamlit 1.68.0 on 18 Dec 2026. See `test-log.md` for the exact outcomes, including the fixed initial test selector error. AI network calls are mocked; no live Groq claim is made.

Original prompt `analysis_prompt_v1.txt` was vague about the shape of tips. The revised prompt explicitly specifies JSON structure, evidence, exactly five distinct actions, no calculation, and uncertainty. The mocked before/after contract test rejects the generic fixture and accepts the structured fixture. This shows the validator can distinguish them, **not** that the actual model improved.

For real prompt evaluation, after adding a Groq key run:

```powershell
.\.venv\Scripts\python.exe retest_live.py
```

Both prompts receive identical facts. Record the actual contract results and review each tip against evidence, count unsupported claims, then state whether the revised prompt helped. Live retest is pending until a key is configured.

## Responsible AI

- Sample rates only; not official bills or financial advice.
- Use anonymous/synthetic data. Do not upload personal or confidential records. Avoid putting them in free-text requests.
- Prompt inputs use aggregates only; never pass an entire CSV to Groq.
- Review advice for grounding, causation and practical safety. Never turn off critical or medical equipment for savings.
- API key from Streamlit Secrets or local .env; never hardcoded or committed.
- AI advises and parses; Python calculates.

## GitHub upload (Windows PowerShell)

Create a new empty repository called `Household-Energy-Usage-Advisor` at https://github.com/new under your account (choose public if suitable for your class). Do not initialize it with a README, gitignore or license if using the following commands. In the extracted project folder:

```powershell
git init
git add energy.py advisor.py generate_data.py data prompts requirements.txt .env.example .gitignore
git commit -m "Build energy analytics and Groq JSON contracts"
git add app.py .streamlit
git commit -m "Add Streamlit dashboard and what-if comparison"
git add README.md tests test-log.md retest_live.py
git commit -m "Document validation, prompt retest and deployment"
git status
git branch -M main
git remote add origin https://github.com/Varsha-Kancheti/Household-Energy-Usage-Advisor.git
git push -u origin main
```

These commands create a meaningful history on your computer; this ZIP does not contain a committed Git repository. If Git prompts for authentication, use your own GitHub account. Confirm `.env` and `.streamlit/secrets.toml` are not in the repository. Check `git status` before pushing. If your GitHub username or repository name differs, replace the remote URL.

## Deploy on Streamlit Community Cloud

1. Visit https://share.streamlit.io/ and sign in with GitHub.
2. Choose **Create app** → deploy an existing app. Select your new repository, branch `main`, and main file `app.py`.
3. In Advanced settings, select Python 3.12 if available. Open Secrets and add these values privately:
   ```toml
   GROQ_API_KEY = "your_actual_key_here"
   GROQ_MODEL = "llama-3.3-70b-versatile"
   ```
4. Deploy. Wait for dependencies to install and open the generated app URL.
5. Test the sample, generate AI insights, and ask a what-if question. If needed, open the app settings to update secrets. Run the live retest and record the outcomes.
6. Replace the pending links below with the actual GitHub URL and generated Streamlit URL. Commit and push your README/test-log edits. Submit both links to T.I.M.E.

**GitHub repository:** Pending upload by student.  
**Live app link:** Pending deployment by student. No deployment has been claimed.

Official references:
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management
- https://console.groq.com/docs/model/llama-3.3-70b-versatile

## File layout

```text
app.py                  Streamlit UI
energy.py               Data validation, aggregation, tariff and scenarios
advisor.py              Groq calls and strict output validation
generate_data.py        Reproducible synthetic data
retest_live.py           Optional live prompt comparison
requirements.txt        Dependencies
.env.example            Empty API key template
.gitignore              Excludes secrets and temporary files
.streamlit/config.toml  Dashboard theme
data/energy_usage.csv   184 synthetic records
prompts/                Original and revised analysis prompts, what-if prompt
tests/                  Unit and Streamlit application tests
test-log.md             Actual test outcomes and remaining live checks
README.md               Setup and deployment guide
```
