# Productivity Sample 1: Project Summary

## AI-28 Household Energy Usage Advisor

The Household Energy Usage Advisor is a Streamlit application created for the T.I.M.E. Generative AI placement-training mini-project. It uses synthetic daily household electricity readings to show usage trends and support basic energy-use decisions.

Users can select a household and billing month, view daily, weekly and monthly trends, inspect aggregate information, and compare hypothetical usage changes. The application includes a sample progressive-slab tariff for educational estimates. The tariff is illustrative, not an official utility tariff.

The application uses Python and Pandas for data validation, aggregation and bill calculations, Streamlit for the interface, and Altair for charts. Groq is used for selected language tasks such as generating advice or interpreting supported what-if requests. The model does not calculate bills; Python validates scenario inputs and calculates current and projected amounts.

The project uses synthetic data and documents its limitations. AI-generated advice should be checked by a person, and correlation should not be treated as proof of cause. The evaluator's 24 Dec 2026 re-check reported that the app opened and its own tests passed (21 passed, 0 failed). The evaluator could not confirm an AI answer with its stand-in AI, so that result is not described as a successful live AI test.
