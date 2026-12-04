
import re

from agents.llm_client import LLMClient
from utils.schema_context import get_schema_context


class SQLAgent:

    def __init__(self):

        self.llm = LLMClient()

    def clean_sql(self, response):

        match = re.fullmatch(
            r"\s*```(?:sql)?\s*(.*?)\s*```\s*",
            response,
            flags=re.IGNORECASE | re.DOTALL
        )

        if match:
            return match.group(1).strip()

        return response.strip()

    def generate_sql(self, question):

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        schema = get_schema_context()

        prompt = f"""
You are a healthcare analytics SQL assistant.

Generate one DuckDB SELECT query.

DATABASE SCHEMA:
{schema}

RULES:
- Use only reporting.claim_summary.
- Use only the listed column names.
- Generate only SELECT queries.
- Do not modify database records.
- Do not access external files.
- Return only SQL.
- Do not provide explanations.
- Limit detailed results to 100 rows.

USER QUESTION:
{question}

SQL:
"""

        response = self.llm.generate(prompt)

        return self.clean_sql(response)


if __name__ == "__main__":

    agent = SQLAgent()

    questions = [
        "How many healthcare claims are there?",
        "What is the total claim payment amount?",
        "How many unique patients are there?",
        "Show the top 5 providers by total charges.",
        "Show monthly claim counts."
    ]

    for question in questions:

        print("\n" + "=" * 60)
        print("QUESTION:", question)

        try:
            sql = agent.generate_sql(question)
            print("GENERATED SQL:")
            print(sql)

        except Exception as error:
            print("ERROR:", error)
