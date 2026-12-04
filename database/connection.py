
import duckdb
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "healthcare.duckdb"


def get_connection():
    """Create a read-only DuckDB connection."""

    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    return duckdb.connect(
        str(DB_PATH),
        read_only=True,
        config={"enable_external_access": "false"}
    )


def get_tables():
    """Retrieve tables across all healthcare schemas."""

    con = get_connection()

    try:
        return con.execute("""
            SELECT
                table_schema,
                table_name,
                table_type
            FROM information_schema.tables
            WHERE table_schema IN (
                'raw', 'staging', 'reporting'
            )
            ORDER BY table_schema, table_name
        """).fetchdf()

    finally:
        con.close()


def test_connection():

    print("Database connected successfully!")
    print(f"Database path: {DB_PATH}")

    tables = get_tables()

    print("\nAvailable tables:")
    print(tables.to_string(index=False))

    print(f"\nTotal tables: {len(tables)}")


if __name__ == "__main__":
    test_connection()
