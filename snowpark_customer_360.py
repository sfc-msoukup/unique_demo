"""
UNIQUE CDP — Customer 360 View (RFM Segmentation + CLV)
Snowpark Python script that builds V_CUSTOMER_360 in DEMO_DB.UNQUE.

Run locally:  python snowpark_customer_360.py
Or paste cells into a Snowflake Notebook.
"""

from snowflake.snowpark import Session
from snowflake.snowpark.functions import (
    col, lit, count, sum as sum_, avg, max as max_, min as min_,
    datediff, current_date, ntile, when, round as round_,
)
from snowflake.snowpark.window import Window

# ── Connection ────────────────────────────────────────────────
# When running locally, fill in your credentials.
# In a Snowflake Notebook, replace with:  session = get_active_session()
CONNECTION_PARAMS = {
    "account":   "SFSENORTHAMERICA-MSOUKUP_AWS1",
    "user":      "MSOUKUP",
    "role":      "ACCOUNTADMIN",
    "warehouse": "DEMO_WH",
    "database":  "DEMO_DB",
    "schema":    "UNQUE",
    "authenticator": "externalbrowser",   # SSO — change if using password
}


def build_customer_360(session: Session) -> None:
    """Build and register V_CUSTOMER_360 as a Snowflake view."""

    # ── 1. Base transaction metrics per customer ─────────────
    txn = session.table("FACT_TRANSACTIONS")

    customer_metrics = (
        txn.group_by("CUSTOMER_ID")
        .agg(
            datediff("day", max_("TXN_DATE"), current_date()).alias("RECENCY_DAYS"),
            count("TXN_ID").alias("FREQUENCY"),
            sum_("TOTAL_AMOUNT").alias("MONETARY"),
            avg("TOTAL_AMOUNT").alias("AVG_ORDER_VALUE"),
            min_("TXN_DATE").alias("FIRST_PURCHASE_DATE"),
            max_("TXN_DATE").alias("LAST_PURCHASE_DATE"),
        )
    )

    # ── 2. RFM scoring (1-5 quintiles) ───────────────────────
    # Recency: lower days = better = higher score (DESC ordering for NTILE)
    # Frequency & Monetary: higher = better = higher score (ASC ordering)
    w_recency   = Window.order_by(col("RECENCY_DAYS").desc())
    w_frequency = Window.order_by(col("FREQUENCY").asc())
    w_monetary  = Window.order_by(col("MONETARY").asc())

    rfm_scored = (
        customer_metrics
        .with_column("R_SCORE", ntile(5).over(w_recency))
        .with_column("F_SCORE", ntile(5).over(w_frequency))
        .with_column("M_SCORE", ntile(5).over(w_monetary))
    )

    # ── 3. RFM segment labels ────────────────────────────────
    r = col("R_SCORE")
    f = col("F_SCORE")
    m = col("M_SCORE")

    rfm_segmented = rfm_scored.with_column(
        "RFM_SEGMENT",
        when((r >= 4) & (f >= 4) & (m >= 4), lit("Champions"))
        .when((r >= 3) & (f >= 3) & (m >= 3), lit("Loyal"))
        .when((r >= 4) & (f >= 1) & (m >= 1), lit("Recent Customers"))
        .when((r >= 3) & (f >= 1) & (m >= 3), lit("Potential Loyalist"))
        .when((r >= 3) & (f >= 3) & (m >= 1), lit("Promising"))
        .when((r <= 2) & (f >= 3) & (m >= 3), lit("At Risk"))
        .when((r <= 2) & (f >= 4) & (m >= 4), lit("Cant Lose"))
        .when((r <= 2) & (f <= 2) & (m <= 2), lit("Hibernating"))
        .otherwise(lit("Need Attention"))
    )

    # ── 4. Customer Lifetime Value (simple) ──────────────────
    #   CLV = Avg Order Value × Frequency × Lifespan (years)
    rfm_with_clv = rfm_segmented.with_column(
        "CLV",
        round_(
            col("AVG_ORDER_VALUE")
            * col("FREQUENCY")
            * (datediff("day", col("FIRST_PURCHASE_DATE"), col("LAST_PURCHASE_DATE")) / lit(365)),
            2,
        ),
    )

    # ── 5. Preferred channel per customer ────────────────────
    #   ROW_NUMBER() via SQL subquery — cleanest way to pick the
    #   top-1 channel per customer in Snowpark.
    preferred_channel_df = session.sql("""
        SELECT CUSTOMER_ID AS PC_CUSTOMER_ID, CHANNEL AS PREFERRED_CHANNEL
        FROM (
            SELECT CUSTOMER_ID, CHANNEL,
                   ROW_NUMBER() OVER (PARTITION BY CUSTOMER_ID ORDER BY COUNT(*) DESC) AS rn
            FROM DEMO_DB.UNQUE.FACT_TRANSACTIONS
            GROUP BY CUSTOMER_ID, CHANNEL
        )
        WHERE rn = 1
    """)

    # ── 6. Join everything ───────────────────────────────────
    customers = session.table("DIM_CUSTOMERS")
    stores    = session.table("DIM_STORES")

    # Region mapping via store
    stores_with_region = stores.with_column(
        "REGION",
        when(col("COUNTRY_CODE").isin("US", "CA", "BR", "MX"), lit("Americas"))
        .when(col("COUNTRY_CODE").isin("FR", "ZA"), lit("EMEA"))
        .when(col("COUNTRY_CODE").isin("JP", "AU"), lit("APAC"))
    ).select(
        col("STORE_ID").alias("S_STORE_ID"),
        col("CITY_NAME"),
        col("COUNTRY_CODE"),
        col("REGION"),
    )

    customer_360 = (
        rfm_with_clv
        .join(customers, "CUSTOMER_ID")
        .join(stores_with_region, col("STORE_ID") == col("S_STORE_ID"))
        .join(preferred_channel_df, col("CUSTOMER_ID") == col("PC_CUSTOMER_ID"))
        .select(
            col("CUSTOMER_ID"),
            col("FIRST_NAME"),
            col("LAST_NAME"),
            col("EMAIL"),
            col("PHONE"),
            col("REGION"),
            col("CITY_NAME"),
            col("COUNTRY_CODE"),
            col("SIGNUP_DATE"),
            col("FIRST_PURCHASE_DATE"),
            col("LAST_PURCHASE_DATE"),
            col("RECENCY_DAYS"),
            col("FREQUENCY"),
            round_(col("MONETARY"), 2).alias("TOTAL_SPEND"),
            round_(col("AVG_ORDER_VALUE"), 2).alias("AVG_ORDER_VALUE"),
            col("PREFERRED_CHANNEL"),
            col("R_SCORE"),
            col("F_SCORE"),
            col("M_SCORE"),
            col("RFM_SEGMENT"),
            col("CLV"),
        )
    )

    # ── 7. Register as a view ────────────────────────────────
    customer_360.create_or_replace_view("DEMO_DB.UNQUE.V_CUSTOMER_360")
    print("✓ V_CUSTOMER_360 created successfully")

    # Quick sanity check
    result = session.sql("SELECT COUNT(*) AS CNT, COUNT(DISTINCT RFM_SEGMENT) AS SEGMENTS FROM DEMO_DB.UNQUE.V_CUSTOMER_360").collect()
    print(f"  Rows: {result[0]['CNT']}  |  Distinct segments: {result[0]['SEGMENTS']}")


# ── Main ─────────────────────────────────────────────────────
if __name__ == "__main__":
    session = Session.builder.configs(CONNECTION_PARAMS).create()
    try:
        build_customer_360(session)
    finally:
        session.close()
