
import pytest

from database.query_engine import (
    execute_query,
    validate_sql,
    get_database_schema
)


def test_valid_select():
    assert validate_sql("SELECT 1") is True


def test_claim_count():
    result = execute_query("""
        SELECT COUNT(*) AS total_claims
        FROM reporting.claim_summary
    """)

    assert result.iloc[0]["total_claims"] == 9421


def test_patient_count():
    result = execute_query("""
        SELECT COUNT(*) AS total_patients
        FROM raw.patients
    """)

    assert result.iloc[0]["total_patients"] == 108


def test_delete_blocked():
    with pytest.raises(ValueError):
        validate_sql("DELETE FROM raw.claims")


def test_drop_blocked():
    with pytest.raises(ValueError):
        validate_sql("DROP TABLE raw.claims")


def test_update_blocked():
    with pytest.raises(ValueError):
        validate_sql("""
            UPDATE raw.claims
            SET Id = 'test'
        """)


def test_insert_blocked():
    with pytest.raises(ValueError):
        validate_sql("""
            INSERT INTO raw.claims
            VALUES ('test')
        """)


def test_multiple_statements_blocked():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT 1; DROP TABLE raw.claims;"
        )


def test_empty_query_blocked():
    with pytest.raises(ValueError):
        validate_sql("")


def test_row_limit():
    result = execute_query("""
        SELECT claim_id
        FROM reporting.claim_summary
    """, max_rows=10)

    assert len(result) == 10


def test_payment_reconciliation():
    result = execute_query("""
        SELECT
            SUM(total_charges) -
            SUM(total_payments) AS difference
        FROM reporting.claim_summary
    """)

    assert result.iloc[0]["difference"] == 0


def test_database_schema():
    schema = get_database_schema()

    assert not schema.empty

    assert "claim_summary" in (
        schema["table_name"].values
    )
