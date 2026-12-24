# Personal Reflection

Working on this Generative AI portfolio helped me understand that building an AI application involves more than connecting a model to a user interface. I had to think about the problem, prepare data, write prompts, validate outputs, test the application and explain its limitations.

In my AI-28 Household Energy Usage Advisor project, I practised Python, Pandas, Streamlit, charts and Groq API integration. One important design choice was keeping electricity-bill calculations in Python instead of asking the language model to calculate them. This made the calculation logic easier to inspect and test.

I also learned that prompts work better when they include clear context, a target audience, limits and an expected output format. Structured JSON can help an application process a model response, but the response still needs validation. A model can return incomplete or unexpected content, so I should not assume every AI answer is correct.

The deployment and evaluation process taught me to distinguish local automated tests from live AI checks. A passing unit-test result does not by itself prove that a hosted model call works. I need to test the complete user flow and report the result honestly.

My next steps are to improve my prompt-writing skills, practise more Python debugging, test AI responses with varied inputs and keep learning how to build safe and useful AI tools. I also want to explain my design choices clearly when presenting a project.

This reflection describes the work and lessons represented in this portfolio; it does not claim that every planned improvement has already been completed.
