
from database.query_engine import get_database_schema
from config import ALLOWED_AI_TABLES


def get_schema_context():

    schema = get_database_schema()

    lines = []

    for (schema_name, table_name), columns in schema.groupby(
        ["table_schema", "table_name"]
    ):

        full_table_name = f"{schema_name}.{table_name}"

        if full_table_name not in ALLOWED_AI_TABLES:
            continue

        lines.append(f"Table: {full_table_name}")

        for _, row in columns.iterrows():

            lines.append(
                f"  {row['column_name']} "
                f"({row['data_type']})"
            )

    if not lines:
        raise RuntimeError("Allowed database schema not found.")

    return "\n".join(lines)


if __name__ == "__main__":

    print("HEALTHCARE DATABASE SCHEMA")
    print("=" * 50)
    print(get_schema_context())
