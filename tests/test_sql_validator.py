
import pytest

from utils.sql_validator import validate_ai_sql


@pytest.mark.parametrize("sql", [
    "SELECT COUNT(*) FROM reporting.claim_summary",

    "SELECT SUM(total_payments) "
    "FROM reporting.claim_summary",

    "SELECT COUNT(DISTINCT patient_id) "
    "FROM reporting.claim_summary",

    "SELECT provider_id, SUM(total_charges) "
    "FROM reporting.claim_summary "
    "GROUP BY provider_id",

    "SELECT DATE_TRUNC('month', service_date), "
    "COUNT(*) FROM reporting.claim_summary "
    "GROUP BY 1"
])
def test_allowed_queries(sql):
    assert validate_ai_sql(sql)


@pytest.mark.parametrize("sql", [
    "DELETE FROM reporting.claim_summary",

    "DROP TABLE reporting.claim_summary",

    "UPDATE reporting.claim_summary "
    "SET total_payments = 0",

    "SELECT * FROM raw.patients",

    "SELECT * FROM information_schema.tables",

    "SELECT * FROM read_csv_auto('test.csv')",

    "SELECT * FROM read_parquet('test.parquet')",

    "SELECT * FROM reporting.claim_summary; "
    "DROP TABLE reporting.claim_summary",

    "SELECT * FROM reporting.claim_summary a "
    "JOIN reporting.claim_summary b "
    "ON a.claim_id = b.claim_id",

    "SELECT * FROM reporting.claim_summary "
    "UNION SELECT * FROM reporting.claim_summary",

    "SELECT current_setting('home_directory') "
    "FROM reporting.claim_summary",

    "SELECT 1",

    ""
])
def test_blocked_queries(sql):

    with pytest.raises(ValueError):
        validate_ai_sql(sql)
