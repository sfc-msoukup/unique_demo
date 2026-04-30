"""
UNIQUE CDP — Weather × Sales Correlation View
Snowpark Python script that builds V_WEATHER_SALES_CORRELATION in DEMO_DB.UNQUE.

Joins daily store sales from FACT_TRANSACTIONS to Weather Source marketplace
data (POINT_HISTORY_DAY) — the key "3rd party enrichment" story for the demo.

Run locally:  python snowpark_weather_sales.py
Or paste cells into a Snowflake Notebook.
"""

from snowflake.snowpark import Session
from snowflake.snowpark.functions import (
    col, lit, count, sum as sum_, avg, when, round as round_,
)

# ── Connection ────────────────────────────────────────────────
CONNECTION_PARAMS = {
    "account":   "SFSENORTHAMERICA-MSOUKUP_AWS1",
    "user":      "MSOUKUP",
    "role":      "ACCOUNTADMIN",
    "warehouse": "DEMO_WH",
    "database":  "DEMO_DB",
    "schema":    "UNQUE",
    "authenticator": "externalbrowser",
}

# Fully-qualified Weather Source table from the Marketplace share
WEATHER_HISTORY = (
    "GLOBAL_WEATHER__CLIMATE_DATA_BY_PELMOREX_WEATHER_SOURCE"
    ".PWS_BI_SAMPLE.POINT_HISTORY_DAY"
)


def build_weather_sales(session: Session) -> None:
    """Build and register V_WEATHER_SALES_CORRELATION as a Snowflake view."""

    # ── 1. Daily sales aggregated by store ───────────────────
    txn    = session.table("FACT_TRANSACTIONS")
    stores = session.table("DIM_STORES")

    daily_sales = (
        txn.join(stores, "STORE_ID")
        .group_by(
            col("STORE_ID"),
            col("STORE_NAME"),
            col("CITY_NAME"),
            col("COUNTRY_CODE"),
            col("TXN_DATE"),
        )
        .agg(
            count("TXN_ID").alias("NUM_TRANSACTIONS"),
            sum_("QTY").alias("TOTAL_UNITS"),
            sum_("TOTAL_AMOUNT").alias("DAILY_REVENUE"),
            avg("TOTAL_AMOUNT").alias("AVG_ORDER_VALUE"),
        )
        .with_column(
            "REGION",
            when(col("COUNTRY_CODE").isin("US", "CA", "BR", "MX"), lit("Americas"))
            .when(col("COUNTRY_CODE").isin("FR", "ZA"), lit("EMEA"))
            .when(col("COUNTRY_CODE").isin("JP", "AU"), lit("APAC")),
        )
    )

    # ── 2. Weather Source history (marketplace data) ─────────
    weather = session.table(WEATHER_HISTORY).select(
        col("CITY_NAME").alias("W_CITY_NAME"),
        col("COUNTRY_CODE").alias("W_COUNTRY_CODE"),
        col("DATE_VALID_STD").alias("W_DATE"),
        round_(col("AVG_TEMPERATURE_AIR_2M_F"), 1).alias("AVG_TEMP_F"),
        round_(col("MIN_TEMPERATURE_AIR_2M_F"), 1).alias("MIN_TEMP_F"),
        round_(col("MAX_TEMPERATURE_AIR_2M_F"), 1).alias("MAX_TEMP_F"),
        round_(col("TOT_PRECIPITATION_IN"), 2).alias("PRECIPITATION_IN"),
        round_(col("TOT_SNOWFALL_IN"), 2).alias("SNOWFALL_IN"),
        col("AVG_CLOUD_COVER_TOT_PCT").alias("CLOUD_COVER_PCT"),
        round_(col("AVG_HUMIDITY_RELATIVE_2M_PCT"), 1).alias("HUMIDITY_PCT"),
        round_(col("AVG_TEMPERATURE_FEELSLIKE_2M_F"), 1).alias("FEELS_LIKE_F"),
    )

    # ── 3. Join on city + country + date ─────────────────────
    weather_sales = (
        daily_sales.join(
            weather,
            (col("CITY_NAME") == col("W_CITY_NAME"))
            & (col("COUNTRY_CODE") == col("W_COUNTRY_CODE"))
            & (col("TXN_DATE") == col("W_DATE")),
        )
        .select(
            col("REGION"),
            col("CITY_NAME"),
            col("COUNTRY_CODE"),
            col("STORE_NAME"),
            col("TXN_DATE"),
            col("NUM_TRANSACTIONS"),
            col("TOTAL_UNITS"),
            round_(col("DAILY_REVENUE"), 2).alias("DAILY_REVENUE"),
            round_(col("AVG_ORDER_VALUE"), 2).alias("AVG_ORDER_VALUE"),
            col("AVG_TEMP_F"),
            col("MIN_TEMP_F"),
            col("MAX_TEMP_F"),
            col("FEELS_LIKE_F"),
            col("PRECIPITATION_IN"),
            col("SNOWFALL_IN"),
            col("CLOUD_COVER_PCT"),
            col("HUMIDITY_PCT"),
        )
    )

    # ── 4. Register as a view ────────────────────────────────
    weather_sales.create_or_replace_view("DEMO_DB.UNQUE.V_WEATHER_SALES_CORRELATION")
    print("✓ V_WEATHER_SALES_CORRELATION created successfully")

    # Quick sanity check
    result = session.sql("""
        SELECT COUNT(*) AS ROWS,
               COUNT(DISTINCT CITY_NAME) AS CITIES,
               MIN(TXN_DATE) AS MIN_DATE,
               MAX(TXN_DATE) AS MAX_DATE
        FROM DEMO_DB.UNQUE.V_WEATHER_SALES_CORRELATION
    """).collect()
    row = result[0]
    print(f"  Rows: {row['ROWS']}  |  Cities: {row['CITIES']}  |  Date range: {row['MIN_DATE']} → {row['MAX_DATE']}")


# ── Main ─────────────────────────────────────────────────────
if __name__ == "__main__":
    session = Session.builder.configs(CONNECTION_PARAMS).create()
    try:
        build_weather_sales(session)
    finally:
        session.close()
