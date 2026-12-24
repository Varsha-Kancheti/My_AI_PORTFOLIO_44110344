# Prompt Engineering Practice: Five Before-and-After Examples

## Scoring method
Scores are my self-review, not model benchmark results or T.I.M.E. marks. I used five criteria (one point each): clear task, sufficient context, audience/purpose, constraints, and output format. Scores measure prompt completeness only, not answer accuracy.

## 1. Explain household energy usage
**Original**
> Explain this electricity usage data.

**Improved**
> Act as a careful energy data analyst. Review this anonymised monthly summary: [aggregate kWh, recorded days, average AC hours and peak-use days]. Explain the patterns in simple language for a household user. Separate observations from possible explanations, do not claim correlation proves causation, and give exactly three practical actions. Do not estimate a bill; state what tariff information would be needed.

**Why:** Adds evidence, audience, boundaries and a defined response.
**Self-review:** Original 1/5; improved 5/5.

## 2. Parse a what-if scenario
**Original**
> What if I use less electricity?

**Improved**
> Convert this request into scenario parameters only: [user question]. Return valid JSON in one of these forms: `{"type":"usage_reduction","percent":20}` or `{"type":"ac_reduction","hours_per_day":1}`. Do not include Markdown, bill amounts, explanation or extra keys. If unclear or unsupported, return a short error object. Do not calculate savings.

**Why:** Limits the model to parsing and leaves arithmetic to Python.
**Self-review:** Original 1/5; improved 5/5.

## 3. Debug Python
**Original**
> My Python code is not working. Fix it.

**Improved**
> Act as a Python debugging tutor. Here are the smallest failing example, code, expected output and actual output: [paste all four]. Identify the cause, show the smallest correction, explain changed lines in beginner-friendly English, and suggest at least three tests including an edge case. Do not rewrite unrelated code. If evidence is insufficient, ask one specific question.

**Why:** Requests reproducible evidence and a minimal fix.
**Self-review:** Original 1/5; improved 5/5.

## 4. Summarise a project
**Original**
> Write a summary of my project.

**Improved**
> Summarise these verified project facts for a placement-training reviewer: [paste facts]. Use headings: Problem, Input data, Features, Technology, Role of AI, What Python calculates, Testing evidence, and Limitations. Use 150–200 words and simple professional English. Do not invent performance results, users, savings, tests or deployment details; mark missing facts “not provided.”

**Why:** Defines reader, structure, length and factuality rules.
**Self-review:** Original 1/5; improved 5/5.

## 5. Draft a submission email
**Original**
> Write an email to submit my project.

**Improved**
> Draft a polite, concise email to the T.I.M.E. Chennai training team to submit my Generative AI portfolio. Include placeholders for the GitHub and live application URLs. Mention “AI-28 Household Energy Usage Advisor”. Do not claim approval or that pending tests passed. Include a subject and courteous closing.

**Why:** Supplies recipient, purpose, verified project title and claim boundaries.
**Self-review:** Original 1/5; improved 5/5.

## Reflection
Improved prompts are more specific because they include context, audience, constraints and output format. These scores describe prompt completeness only. AI outputs still need human review and testing.
