from agents.sql_agent import SQLAgent
from utils.sql_validator import validate_ai_sql
from database.query_engine import execute_query
from config import MAX_QUERY_ROWS


class AnalyticsAgent:

    def __init__(self):
        self.sql_agent = SQLAgent()

    def ask(self, question):

        generated_sql = self.sql_agent.generate_sql(question)

        validated_sql = validate_ai_sql(generated_sql)

        result = execute_query(
            validated_sql,
            max_rows=MAX_QUERY_ROWS
        )

        return {
            "question": question,
            "sql": validated_sql,
            "data": result,
            "row_count": len(result)
        }


if __name__ == "__main__":

    agent = AnalyticsAgent()

    questions = [
        "How many healthcare claims are there?",
        "What is the total claim payment amount?",
        "How many unique patients are there?",
        "Show the top 5 providers by total charges.",
        "Show monthly claim counts."
    ]

    for question in questions:

        print("\n" + "=" * 65)
        print("QUESTION:", question)

        try:
            response = agent.ask(question)

            print("\nGENERATED SQL:")
            print(response["sql"])

            print("\nQUERY RESULTS:")
            print(response["data"].to_string(index=False))

            print("\nRows returned:", response["row_count"])

        except Exception as error:
            print("ERROR:", error)
