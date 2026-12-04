
from database.query_engine import execute_query


def claims_overview():

    return execute_query("""
        SELECT
            COUNT(*) AS total_claims,
            COUNT(DISTINCT patient_id) AS patients,
            COUNT(DISTINCT provider_id) AS providers,
            ROUND(SUM(total_charges), 2) AS total_charges,
            ROUND(SUM(total_payments), 2) AS total_payments,
            ROUND(AVG(total_charges), 2) AS avg_claim_amount,
            ROUND(SUM(primary_outstanding), 2)
                AS outstanding_amount
        FROM reporting.claim_summary
    """)


def top_providers():

    return execute_query("""
        WITH provider_totals AS (
            SELECT
                provider_id,
                COUNT(*) AS total_claims,
                SUM(total_charges) AS total_charges,
                SUM(total_payments) AS total_payments
            FROM reporting.claim_summary
            GROUP BY provider_id
        ),
        provider_names AS (
            SELECT Id, MAX(NAME) AS provider_name
            FROM raw.providers
            GROUP BY Id
        )
        SELECT
            c.provider_id,
            p.provider_name,
            c.total_claims,
            ROUND(c.total_charges, 2) AS total_charges,
            ROUND(c.total_payments, 2) AS total_payments
        FROM provider_totals c
        LEFT JOIN provider_names p
            ON c.provider_id = p.Id
        ORDER BY total_charges DESC
        LIMIT 10
    """)


def monthly_claims():

    return execute_query("""
        SELECT
            STRFTIME(service_date, '%Y-%m') AS claim_month,
            COUNT(*) AS total_claims,
            ROUND(SUM(total_charges), 2) AS total_charges,
            ROUND(SUM(total_payments), 2) AS total_payments
        FROM reporting.claim_summary
        WHERE service_date IS NOT NULL
        GROUP BY 1
        ORDER BY 1
    """)


def claim_status_summary():

    return execute_query("""
        SELECT
            primary_status,
            COUNT(*) AS total_claims,
            ROUND(SUM(total_charges), 2) AS total_charges,
            ROUND(SUM(primary_outstanding), 2)
                AS outstanding_amount
        FROM reporting.claim_summary
        GROUP BY primary_status
        ORDER BY total_claims DESC
    """)


def payment_reconciliation():

    return execute_query("""
        SELECT
            ROUND(SUM(total_charges), 2) AS total_charges,
            ROUND(SUM(total_payments), 2) AS total_payments,
            ROUND(SUM(total_adjustments), 2)
                AS total_adjustments,
            ROUND(
                SUM(total_charges) - SUM(total_payments),
                2
            ) AS charge_payment_difference
        FROM reporting.claim_summary
    """)


if __name__ == "__main__":

    reports = {
        "CLAIMS OVERVIEW": claims_overview,
        "TOP 10 PROVIDERS": top_providers,
        "MONTHLY CLAIMS": monthly_claims,
        "CLAIM STATUS SUMMARY": claim_status_summary,
        "PAYMENT RECONCILIATION": payment_reconciliation
    }

    for name, function in reports.items():

        print("\n" + "=" * 70)
        print(name)
        print("=" * 70)

        try:
            print(function().to_string(index=False))
        except Exception as error:
            print(f"ERROR: {error}")
