
import sqlglot
from sqlglot import exp

from config import ALLOWED_AI_TABLES
from database.query_engine import validate_sql


ALLOWED_FUNCTIONS = {
    "COUNT",
    "SUM",
    "AVG",
    "MIN",
    "MAX",
    "ROUND",
    "DATE_TRUNC",
    "TIMESTAMP_TRUNC",
    "STRFTIME",
    "COALESCE",
    "CAST",
    "EXTRACT",
    "YEAR",
    "MONTH",
    "ABS",
    "IF",
    "CASE"
}


def validate_ai_sql(sql):
    """Apply restrictive validation to AI-generated SQL."""

    validate_sql(sql)

    statement = sqlglot.parse_one(
        sql,
        read="duckdb"
    )

    if not isinstance(statement, exp.Select):
        raise ValueError("Only SELECT queries are allowed.")

    # Restrict the first version to simple,
    # single-table analytical queries.
    blocked_nodes = (
        exp.Join,
        exp.Subquery,
        exp.CTE,
        exp.Union,
        exp.Intersect,
        exp.Except,
        exp.Window
    )

    for node in statement.walk():
        if isinstance(node, blocked_nodes):
            raise ValueError(
                f"Unsupported SQL operation: "
                f"{type(node).__name__}"
            )

    tables = list(statement.find_all(exp.Table))

    if len(tables) != 1:
        raise ValueError(
            "Exactly one approved table is required."
        )

    for table in tables:

        if not isinstance(table.this, exp.Identifier):
            raise ValueError(
                "Table functions are not allowed."
            )

        if table.catalog:
            raise ValueError(
                "External catalogs are not allowed."
            )

        table_name = (
            f"{table.db}.{table.name}".lower()
        )

        if table_name not in ALLOWED_AI_TABLES:
            raise ValueError(
                f"Unauthorized table: {table_name}"
            )

    for function in statement.find_all(exp.Func):

        if isinstance(function, exp.Anonymous):
            name = function.name.upper()
        else:
            name = function.sql_name().upper()

        if name not in ALLOWED_FUNCTIONS:
            raise ValueError(
                f"Unauthorized function: {name}"
            )

    return statement.sql(dialect="duckdb")
