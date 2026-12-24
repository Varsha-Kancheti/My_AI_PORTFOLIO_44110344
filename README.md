# Generative AI Learning Portfolio

**Name:** Kancheti Varsha Vishnu Sai  
**Register Number:** 44110344  
**Degree:** B.E. Computer Science and Engineering  
**Institution:** Sathyabama Institute of Science and Technology, Chennai  
**Training context:** T.I.M.E. Chennai – Generative AI placement training

## About
This repository records my Generative AI learning activities: prompt design and improvement, an AI-assisted coding/debugging example, productivity samples, a personal reflection, and my individual AI mini-project.

## Skills and tools practised
- Python programming and debugging
- Prompt writing, context setting, constraints and output formatting
- Streamlit for an interactive Python application
- Pandas for CSV validation, filtering and aggregation
- Altair for data visualisation
- Groq API integration and structured JSON responses
- Input/output validation and error handling
- Python `unittest`, Git and GitHub
- Responsible AI: synthetic/anonymised data, human review and secret management

These are skills practised in the work represented here, not a claim of formal certification.

## Portfolio contents
| Requirement | Location |
|---|---|
| Five prompt templates, before/after versions and self-review scores | [portfolio/prompt_engineering.md](portfolio/prompt_engineering.md) |
| AI-assisted coding example and bug correction | [portfolio/ai_coding.md](portfolio/ai_coding.md) |
| Summary, professional email and slide outline | [portfolio/productivity/](portfolio/productivity/) |
| Personal reflection | [portfolio/reflection.md](portfolio/reflection.md) |
| Individual AI mini-project | [mini_project/](mini_project/) |

## Individual mini-project: AI-28 Household Energy Usage Advisor
The Streamlit application analyses synthetic household electricity readings, displays usage trends, estimates bills using an illustrative progressive slab tariff, and provides evidence-linked energy advice and what-if comparisons. Python performs all bill calculations; the language model is not used to calculate bills.

- **Live application:** https://myaiportfolio44110344-gpuhphw2dvdajowy8ihg7f.streamlit.app/
- **GitHub repository:** https://github.com/Varsha-Kancheti/My_AI_PORTFOLIO_44110344
- **Project documentation:** [mini_project/README.md](mini_project/README.md)

The T.I.M.E. re-check dated 24 Dec 2026 reported that the app opened and its own tests showed 21 passed and 0 failed. The evaluator could not confirm an AI answer using its stand-in AI; this portfolio does not claim that check passed. See [mini_project/test-log.md](mini_project/test-log.md) and [mini_project/README.md](mini_project/README.md).

## Responsible use and security
- Never commit API keys, passwords, tokens, `.env` files or Streamlit secrets.
- Use synthetic or anonymised data for demonstrations.
- Check AI-generated content before relying on it.
- Keep deterministic calculations in tested Python code rather than asking an LLM to calculate them.
- Prompt scores in this portfolio are self-review scores against a stated checklist, not model benchmark results or instructor marks.

## Repository structure
```text
README.md
mini_project/                 # Existing AI-28 application; retained
portfolio/
  prompt_engineering.md
  ai_coding.md
  productivity/
    summary.md
    professional_email.md
    presentation_outline.md
  reflection.md
```
