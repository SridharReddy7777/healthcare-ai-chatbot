
import pandas as pd
import sqlglot
from sqlglot import exp
from database.connection import get_connection


def validate_sql(sql):
    """Perform basic read-only SQL validation."""

    if not sql or not sql.strip():
        raise ValueError("SQL query cannot be empty.")

    statements = sqlglot.parse(sql, read="duckdb")

    if len(statements) != 1:
        raise ValueError("Only one SQL statement is allowed.")

    statement = statements[0]

    if not isinstance(statement, exp.Select):
        raise ValueError("Only SELECT queries are allowed.")

    return True


def execute_query(sql, max_rows=1000):
    """Execute a validated query and return a DataFrame."""

    validate_sql(sql)

    if not isinstance(max_rows, int) or max_rows < 1:
        raise ValueError("Invalid row limit.")

    con = get_connection()

    try:
        clean_sql = sql.strip().rstrip(";")

        limited_sql = f"""
            SELECT *
            FROM ({clean_sql}) AS query_result
            LIMIT {max_rows}
        """

        return con.execute(limited_sql).fetchdf()

    finally:
        con.close()


def get_database_schema():
    """Retrieve database metadata for the future AI agent."""

    con = get_connection()

    try:
        return con.execute("""
            SELECT
                table_schema,
                table_name,
                column_name,
                data_type
            FROM information_schema.columns
            WHERE table_schema IN (
                'raw', 'staging', 'reporting'
            )
            ORDER BY
                table_schema,
                table_name,
                ordinal_position
        """).fetchdf()

    finally:
        con.close()


if __name__ == "__main__":

    print("Testing Healthcare SQL Query Engine")

    sql = """
        SELECT
            COUNT(*) AS total_claims,
            COUNT(DISTINCT patient_id) AS unique_patients,
            SUM(total_charges) AS total_charges,
            SUM(total_payments) AS total_payments,
            SUM(total_adjustments) AS total_adjustments
        FROM reporting.claim_summary
    """

    result = execute_query(sql)

    print("\nQuery executed successfully!")
    print(result.to_string(index=False))
