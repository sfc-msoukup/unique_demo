"""
UNIQUE Customer 360 CDP — Streamlit Dashboard
5-page app powered by Snowpark views in DEMO_DB.UNQUE.

Run locally:   streamlit run streamlit_app.py
In Snowflake:  Upload to a Streamlit-in-Snowflake app.
"""

import streamlit as st
import altair as alt
import pandas as pd
import numpy as np
import pydeck as pdk
from snowflake.snowpark import Session
from snowflake.snowpark.functions import col

# ── Page Config ──────────────────────────────────────────────
st.set_page_config(
    page_title="UNIQUE — Customer 360 CDP",
    page_icon="🔴",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── UNIQLO Theme CSS ─────────────────────────────────────────
UNIQLO_CSS = """
<style>
    /* --- Global --- */
    .stApp {
        background-color: #FFFFFF;
        color: #1A1A1A;
    }

    /* --- Sidebar --- */
    section[data-testid="stSidebar"] {
        background-color: #1A1A1A !important;
        color: #FFFFFF !important;
    }
    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stRadio label span,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #FF0000 !important;
    }

    /* --- Headers --- */
    h1, .stMarkdown h1 {
        color: #FF0000 !important;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    h2, h3, .stMarkdown h2, .stMarkdown h3 {
        color: #1A1A1A !important;
        font-weight: 600;
    }

    /* --- Metric cards --- */
    [data-testid="stMetric"] {
        background-color: #F5F5F5;
        border-left: 4px solid #FF0000;
        padding: 12px 16px;
        border-radius: 4px;
    }
    [data-testid="stMetric"] label {
        color: #757575 !important;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    [data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #1A1A1A !important;
        font-weight: 700;
    }

    /* --- Tabs --- */
    .stTabs [data-baseweb="tab"] {
        color: #757575;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        color: #FF0000 !important;
        border-bottom-color: #FF0000 !important;
    }

    /* --- Dataframes / tables --- */
    .stDataFrame {
        border: 1px solid #E0E0E0;
        border-radius: 4px;
    }

    /* --- Radio buttons (main content area) --- */
    .stMainBlockContainer .stRadio > div[role="radiogroup"] label span,
    .stMainBlockContainer .stRadio > div[role="radiogroup"] label p {
        color: #1A1A1A !important;
    }

    /* --- Radio buttons (sidebar — red) --- */
    section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] label span,
    section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] label p {
        color: #FF0000 !important;
    }

    /* --- Divider --- */
    hr {
        border-color: #E0E0E0 !important;
    }

    /* --- Red accent badge --- */
    .rfm-badge {
        background-color: #FF0000;
        color: white;
        padding: 4px 14px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.95rem;
        display: inline-block;
    }
    .rfm-badge-at-risk {
        background-color: #C00000;
    }
    .rfm-badge-hibernating {
        background-color: #757575;
    }
    .rfm-badge-loyal {
        background-color: #1A1A1A;
    }
</style>
"""
st.markdown(UNIQLO_CSS, unsafe_allow_html=True)

# ── Snowflake Connection ─────────────────────────────────────
# For Streamlit-in-Snowflake, use:  session = get_active_session()
# Reads from ~/.snowflake/connections.toml (MSOUKUP_AWS1 connection)


@st.cache_resource
def get_session():
    session = Session.builder.configs({"connection_name": "MSOUKUP_AWS1"}).create()
    session.sql("USE DATABASE DEMO_DB").collect()
    session.sql("USE SCHEMA UNQUE").collect()
    return session


session = get_session()


# ── Data Loading (cached) ───────────────────────────────────
@st.cache_data(ttl=600)
def load_customer_360():
    return session.table("V_CUSTOMER_360").to_pandas()


@st.cache_data(ttl=600)
def load_sales_by_region():
    return session.table("V_SALES_BY_REGION").to_pandas()


@st.cache_data(ttl=600)
def load_weather_sales():
    return session.table("V_WEATHER_SALES_CORRELATION").to_pandas()


@st.cache_data(ttl=600)
def load_channel_mix():
    return session.table("V_CHANNEL_MIX").to_pandas()


@st.cache_data(ttl=600)
def load_product_performance():
    return session.table("V_PRODUCT_PERFORMANCE").to_pandas()


@st.cache_data(ttl=600)
def load_stores():
    return session.table("DIM_STORES").to_pandas()


# ── Altair color scheme ──────────────────────────────────────
# Date filter options (shared across pages)
DATE_FILTER_OPTIONS = {"All": None, "Last Year": 365, "Last 180 Days": 180, "Last 90 Days": 90}

UNIQLO_RED = "#FF0000"
UNIQLO_DARK_RED = "#C00000"
UNIQLO_BLACK = "#1A1A1A"
UNIQLO_GRAY = "#757575"
UNIQLO_LIGHT = "#F5F5F5"

REGION_COLORS = {"Americas": UNIQLO_RED, "EMEA": "#757575", "APAC": "#BFBFBF"}
CHANNEL_COLORS = {"retail": UNIQLO_RED, "online": "#D4A574", "mobile": "#E8C9A0"}

SEGMENT_COLORS = {
    "Champions": "#FF0000",
    "Loyal": "#C00000",
    "Recent Customers": "#D4A574",
    "Potential Loyalist": "#8B0000",
    "Promising": "#E8C9A0",
    "At Risk": "#FF4444",
    "Cant Lose": "#C8956C",
    "Hibernating": "#F0DCC0",
    "Need Attention": "#B8835A",
}


# ── Sidebar Navigation ──────────────────────────────────────
with st.sidebar:
    st.markdown("# UNIQUE")
    st.markdown("**Customer 360 CDP**")
    st.markdown("---")
    page = st.radio(
        "Navigate",
        [
            "Regional KPIs",
            "Customer 360",
            "Segmentation",
            "Product Performance",
            "Weather × Sales",
            "Data Validation",
        ],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.caption("Powered by Snowflake + Snowpark")


# ═════════════════════════════════════════════════════════════
# PAGE 1 — Customer 360 Overview
# ═════════════════════════════════════════════════════════════
if page == "Customer 360":
    st.markdown("# Customer 360 Overview")
    df = load_customer_360()

    col_seg, col_cust = st.columns([1, 2])
    with col_seg:
        segments = ["All"] + sorted(df["RFM_SEGMENT"].unique().tolist())
        seg_filter = st.selectbox("Filter by segment", segments)

    # Apply segment filter first, then populate customer dropdown
    filtered = df.copy()
    if seg_filter != "All":
        filtered = filtered[filtered["RFM_SEGMENT"] == seg_filter]

    with col_cust:
        customer_ids = sorted(filtered["CUSTOMER_ID"].unique().tolist())
        selected_id = st.selectbox("Select Customer ID", customer_ids)

    st.markdown(f"**{len(filtered):,}** customers in segment")

    cust = filtered[filtered["CUSTOMER_ID"] == selected_id].iloc[0]

    # Segment badge
    badge_class = "rfm-badge"
    if cust["RFM_SEGMENT"] in ("At Risk", "Cant Lose"):
        badge_class += " rfm-badge-at-risk"
    elif cust["RFM_SEGMENT"] == "Hibernating":
        badge_class += " rfm-badge-hibernating"
    elif cust["RFM_SEGMENT"] == "Loyal":
        badge_class += " rfm-badge-loyal"

    st.markdown("---")
    st.markdown("### Customer Profile")

    profile_left, profile_right = st.columns([2, 1])
    with profile_left:
        st.markdown(f"**{cust['FIRST_NAME']} {cust['LAST_NAME']}**")
        st.markdown(f"{cust['EMAIL']}")
        st.markdown(f"{cust['PHONE']}  ·  {cust['CITY_NAME'].replace('_', ' ').title()}, {cust['COUNTRY_CODE']}  ·  {cust['REGION']}")
        st.markdown(f"Signed up: {str(cust['SIGNUP_DATE'])[:10]}")
    with profile_right:
        st.markdown(
            f'<span class="{badge_class}">{cust["RFM_SEGMENT"]}</span>',
            unsafe_allow_html=True,
        )
        st.markdown(f"Preferred Channel: **{cust['PREFERRED_CHANNEL']}**")

    # KPI row
    st.markdown("---")
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Spend", f"${cust['TOTAL_SPEND']:,.2f}")
    k2.metric("CLV", f"${cust['CLV']:,.2f}")
    k3.metric("Orders", f"{cust['FREQUENCY']:,}")
    k4.metric("Avg Order", f"${cust['AVG_ORDER_VALUE']:,.2f}")
    k5.metric("Recency", f"{cust['RECENCY_DAYS']} days")

    # RFM Scores
    st.markdown("### RFM Scores")
    r1, r2, r3 = st.columns(3)
    r1.metric("Recency (R)", f"{cust['R_SCORE']} / 5")
    r1.markdown(f"**{cust['RECENCY_DAYS']} days** since last purchase")
    r2.metric("Frequency (F)", f"{cust['F_SCORE']} / 5")
    r2.markdown(f"**{cust['FREQUENCY']:,} orders** lifetime")
    r3.metric("Monetary (M)", f"{cust['M_SCORE']} / 5")
    r3.markdown(f"**${cust['TOTAL_SPEND']:,.2f}** total spend")


# ═════════════════════════════════════════════════════════════
# PAGE 2 — Regional KPIs
# ═════════════════════════════════════════════════════════════
elif page == "Regional KPIs":
    st.markdown("# Regional KPIs")
    df = load_sales_by_region()
    stores = load_stores()

    # Sidebar filters
    with st.sidebar:
        region_filter = st.multiselect(
            "Filter Regions",
            ["Americas", "EMEA", "APAC"],
            default=["Americas", "EMEA", "APAC"],
        )
        date_choice = st.selectbox("Date Range", list(DATE_FILTER_OPTIONS.keys()), key="regional_date")

    df = df[df["REGION"].isin(region_filter)]
    df["TXN_DATE"] = pd.to_datetime(df["TXN_DATE"])
    if DATE_FILTER_OPTIONS[date_choice]:
        cutoff = pd.Timestamp.now() - pd.Timedelta(days=DATE_FILTER_OPTIONS[date_choice])
        df = df[df["TXN_DATE"] >= cutoff]

    # Top-level KPIs
    k1, k2, k3 = st.columns(3)
    k1.metric("Total Revenue", f"${df['TOTAL_REVENUE'].sum():,.0f}")
    k2.metric("Total Transactions", f"{df['NUM_TRANSACTIONS'].sum():,.0f}")
    k3.metric("Avg Order Value", f"${df['AVG_ORDER_VALUE'].mean():,.2f}")

    st.markdown("---")

    # Monthly revenue trend by region
    st.markdown("### Monthly Revenue by Region")
    monthly = df.groupby(["TXN_MONTH", "REGION"], as_index=False)["TOTAL_REVENUE"].sum()
    monthly["TXN_MONTH"] = pd.to_datetime(monthly["TXN_MONTH"])

    region_domain = list(REGION_COLORS.keys())
    region_range = [REGION_COLORS[r] for r in region_domain]

    line_chart = (
        alt.Chart(monthly)
        .mark_line(strokeWidth=2.5)
        .encode(
            x=alt.X("TXN_MONTH:T", title="Month"),
            y=alt.Y("TOTAL_REVENUE:Q", title="Revenue ($)", axis=alt.Axis(format="$,.0f")),
            color=alt.Color(
                "REGION:N",
                scale=alt.Scale(domain=region_domain, range=region_range),
                legend=alt.Legend(title="Region"),
            ),
        )
        .properties(height=350)
    )
    st.altair_chart(line_chart, use_container_width=True)

    # Store map + revenue by city
    col_map, col_bar = st.columns([1, 1])

    with col_map:
        st.markdown("### Store Locations")
        store_revenue = df.groupby("CITY_NAME", as_index=False)["TOTAL_REVENUE"].sum()
        map_df = stores.merge(store_revenue, on="CITY_NAME", how="left").fillna(0)
        map_df = map_df.rename(columns={"LATITUDE_DEG": "latitude", "LONGITUDE_DEG": "longitude"})
        # Normalize revenue 0-1 for color gradient and bubble size
        rev_min = map_df["TOTAL_REVENUE"].min()
        rev_max = map_df["TOTAL_REVENUE"].max()
        map_df["REV_NORM"] = (map_df["TOTAL_REVENUE"] - rev_min) / (rev_max - rev_min)
        # Red (low) → Green (high) gradient
        map_df["color_r"] = (255 * (1 - map_df["REV_NORM"])).astype(int)
        map_df["color_g"] = (200 * map_df["REV_NORM"]).astype(int)
        map_df["color_b"] = 0
        map_df["radius"] = 30000 + 120000 * map_df["REV_NORM"]

        layer = pdk.Layer(
            "ScatterplotLayer",
            data=map_df,
            get_position=["longitude", "latitude"],
            get_radius="radius",
            get_fill_color=["color_r", "color_g", "color_b", 180],
            pickable=True,
        )
        view = pdk.ViewState(latitude=20, longitude=0, zoom=1, pitch=0)
        st.pydeck_chart(pdk.Deck(
            layers=[layer],
            initial_view_state=view,
            tooltip={"text": "{STORE_NAME}\nRevenue: ${TOTAL_REVENUE}"},
        ))

    with col_bar:
        st.markdown("### Revenue by City")
        city_rev = (
            df.groupby("CITY_NAME", as_index=False)["TOTAL_REVENUE"]
            .sum()
            .sort_values("TOTAL_REVENUE", ascending=False)
        )
        city_rev["CITY_LABEL"] = city_rev["CITY_NAME"].str.replace("_", " ").str.title()
        bar_chart = (
            alt.Chart(city_rev)
            .mark_bar(color=UNIQLO_RED)
            .encode(
                x=alt.X("TOTAL_REVENUE:Q", title="Revenue ($)", axis=alt.Axis(format="$,.0f")),
                y=alt.Y("CITY_LABEL:N", sort="-x", title=""),
            )
            .properties(height=350)
        )
        st.altair_chart(bar_chart, use_container_width=True)


# ═════════════════════════════════════════════════════════════
# PAGE 3 — Weather × Sales Correlation
# ═════════════════════════════════════════════════════════════
elif page == "Weather × Sales":
    st.markdown("# Weather × Sales Correlation")
    st.caption("3rd party Weather Source data from Snowflake Marketplace — zero-copy, no ETL")

    df = load_weather_sales()
    df["TXN_DATE"] = pd.to_datetime(df["TXN_DATE"])

    # City selector
    cities = sorted(df["CITY_NAME"].unique().tolist())
    city_labels = {c: c.replace("_", " ").title() for c in cities}
    selected_city = st.selectbox(
        "Select City",
        cities,
        format_func=lambda c: city_labels[c],
    )

    city_df = df[df["CITY_NAME"] == selected_city].sort_values("TXN_DATE")

    # KPIs for selected city
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Avg Daily Revenue", f"${city_df['DAILY_REVENUE'].mean():,.0f}")
    k2.metric("Avg Temperature", f"{city_df['AVG_TEMP_F'].mean():.1f}°F")

    # Rainy vs dry comparison
    rainy = city_df[city_df["PRECIPITATION_IN"] > 0]
    dry = city_df[city_df["PRECIPITATION_IN"] == 0]
    k3.metric(
        "Rainy Day Avg Rev",
        f"${rainy['DAILY_REVENUE'].mean():,.0f}" if len(rainy) > 0 else "N/A",
    )
    k4.metric(
        "Dry Day Avg Rev",
        f"${dry['DAILY_REVENUE'].mean():,.0f}" if len(dry) > 0 else "N/A",
    )

    st.markdown("---")

    # Dual chart: revenue bars + temperature line
    st.markdown("### Daily Revenue & Temperature")

    base = alt.Chart(city_df).encode(x=alt.X("TXN_DATE:T", title="Date"))

    bars = base.mark_bar(opacity=0.6, color=UNIQLO_RED).encode(
        y=alt.Y("DAILY_REVENUE:Q", title="Daily Revenue ($)", axis=alt.Axis(format="$,.0f")),
    )

    temp_line = base.mark_line(color="#D4A574", strokeWidth=2.5).encode(
        y=alt.Y(
            "AVG_TEMP_F:Q",
            title="Avg Temp (°F)",
            axis=alt.Axis(titleColor="#D4A574"),
        ),
    )

    dual_chart = alt.layer(bars, temp_line).resolve_scale(y="independent").properties(height=350)
    st.altair_chart(dual_chart, use_container_width=True)

    # Scatter: temp vs revenue
    col_scatter, col_precip = st.columns(2)

    with col_scatter:
        st.markdown("### Temperature vs Revenue")
        scatter = (
            alt.Chart(city_df)
            .mark_circle(size=40, opacity=0.5, color=UNIQLO_RED)
            .encode(
                x=alt.X("AVG_TEMP_F:Q", title="Avg Temperature (°F)"),
                y=alt.Y("DAILY_REVENUE:Q", title="Daily Revenue ($)", axis=alt.Axis(format="$,.0f")),
                tooltip=["TXN_DATE:T", "AVG_TEMP_F:Q", "DAILY_REVENUE:Q"],
            )
        )
        trend = scatter.transform_regression("AVG_TEMP_F", "DAILY_REVENUE").mark_line(
            color="#D4A574", strokeDash=[5, 3]
        )
        st.altair_chart((scatter + trend).properties(height=300), use_container_width=True)

    with col_precip:
        st.markdown("### Precipitation vs Revenue")
        precip_scatter = (
            alt.Chart(city_df)
            .mark_circle(size=40, opacity=0.5, color="#D4A574")
            .encode(
                x=alt.X("PRECIPITATION_IN:Q", title="Precipitation (in)"),
                y=alt.Y("DAILY_REVENUE:Q", title="Daily Revenue ($)", axis=alt.Axis(format="$,.0f")),
                tooltip=["TXN_DATE:T", "PRECIPITATION_IN:Q", "DAILY_REVENUE:Q"],
            )
        )
        precip_trend = precip_scatter.transform_regression(
            "PRECIPITATION_IN", "DAILY_REVENUE"
        ).mark_line(color=UNIQLO_RED, strokeDash=[5, 3])
        st.altair_chart(
            (precip_scatter + precip_trend).properties(height=300),
            use_container_width=True,
        )


# ═════════════════════════════════════════════════════════════
# PAGE 4 — Product Performance
# ═════════════════════════════════════════════════════════════
elif page == "Product Performance":
    st.markdown("# Product Performance")
    df = load_product_performance()

    # Sidebar date filter
    with st.sidebar:
        date_choice = st.selectbox("Date Range", list(DATE_FILTER_OPTIONS.keys()), key="product_date")

    df["TXN_MONTH"] = pd.to_datetime(df["TXN_MONTH"])
    if DATE_FILTER_OPTIONS[date_choice]:
        cutoff = pd.Timestamp.now() - pd.Timedelta(days=DATE_FILTER_OPTIONS[date_choice])
        df = df[df["TXN_MONTH"] >= cutoff]

    # Toggle: revenue vs units
    metric_choice = st.radio(
        "Rank by", ["Revenue", "Units Sold"], horizontal=True
    )
    metric_col = "TOTAL_REVENUE" if metric_choice == "Revenue" else "TOTAL_UNITS_SOLD"
    fmt = "$,.0f" if metric_choice == "Revenue" else ",.0f"

    # Top 10 products
    st.markdown("### Top 10 Products")
    top10 = (
        df.groupby(["PRODUCT_NAME", "CATEGORY"], as_index=False)[metric_col]
        .sum()
        .nlargest(10, metric_col)
    )

    bar = (
        alt.Chart(top10)
        .mark_bar(color=UNIQLO_RED)
        .encode(
            x=alt.X(f"{metric_col}:Q", title=metric_choice, axis=alt.Axis(format=fmt)),
            y=alt.Y("PRODUCT_NAME:N", sort="-x", title=""),
            color=alt.Color(
                "CATEGORY:N",
                scale=alt.Scale(
                    range=[UNIQLO_RED, "#D4A574", "#E8C9A0", UNIQLO_DARK_RED, "#C8956C"]
                ),
            ),
            tooltip=["PRODUCT_NAME", "CATEGORY", f"{metric_col}:Q"],
        )
        .properties(height=400)
    )
    st.altair_chart(bar, use_container_width=True)

    st.markdown("---")

    # Category breakdown + monthly trend
    col_cat, col_trend = st.columns(2)

    with col_cat:
        st.markdown("### Revenue by Category")
        cat_rev = df.groupby("CATEGORY", as_index=False)["TOTAL_REVENUE"].sum().sort_values(
            "TOTAL_REVENUE", ascending=False
        )
        cat_bar = (
            alt.Chart(cat_rev)
            .mark_bar()
            .encode(
                x=alt.X("TOTAL_REVENUE:Q", title="Revenue ($)", axis=alt.Axis(format="$,.0f")),
                y=alt.Y("CATEGORY:N", sort="-x", title=""),
                color=alt.Color(
                    "CATEGORY:N",
                    scale=alt.Scale(
                        range=[UNIQLO_RED, "#D4A574", "#E8C9A0", UNIQLO_DARK_RED, "#C8956C"]
                    ),
                    legend=None,
                ),
            )
            .properties(height=250)
        )
        st.altair_chart(cat_bar, use_container_width=True)

    with col_trend:
        st.markdown("### Monthly Category Trends")
        monthly_cat = df.groupby(
            ["TXN_MONTH", "CATEGORY"], as_index=False
        )["TOTAL_REVENUE"].sum()
        monthly_cat["TXN_MONTH"] = pd.to_datetime(monthly_cat["TXN_MONTH"])

        trend_chart = (
            alt.Chart(monthly_cat)
            .mark_line(strokeWidth=2)
            .encode(
                x=alt.X("TXN_MONTH:T", title="Month"),
                y=alt.Y("TOTAL_REVENUE:Q", title="Revenue ($)", axis=alt.Axis(format="$,.0f")),
                color=alt.Color(
                    "CATEGORY:N",
                    scale=alt.Scale(
                        range=[UNIQLO_RED, "#D4A574", "#E8C9A0", UNIQLO_DARK_RED, "#C8956C"]
                    ),
                ),
            )
            .properties(height=250)
        )
        st.altair_chart(trend_chart, use_container_width=True)

    # Detail table
    st.markdown("### Product Detail")
    detail = (
        df.groupby(
            ["PRODUCT_ID", "SKU", "PRODUCT_NAME", "CATEGORY", "SUBCATEGORY", "LIST_PRICE"],
            as_index=False,
        )
        .agg({"NUM_TRANSACTIONS": "sum", "TOTAL_UNITS_SOLD": "sum", "TOTAL_REVENUE": "sum", "UNIQUE_BUYERS": "sum"})
        .sort_values("TOTAL_REVENUE", ascending=False)
    )
    st.dataframe(
        detail,
        use_container_width=True,
        hide_index=True,
        column_config={
            "TOTAL_REVENUE": st.column_config.NumberColumn("Revenue", format="$%.2f"),
            "LIST_PRICE": st.column_config.NumberColumn("Price", format="$%.2f"),
        },
    )


# ═════════════════════════════════════════════════════════════
# PAGE 5 — Segmentation
# ═════════════════════════════════════════════════════════════
elif page == "Segmentation":
    st.markdown("# RFM Segmentation Analysis")
    df = load_customer_360()

    # Segment distribution
    st.markdown("### Segment Distribution")
    seg_counts = (
        df.groupby("RFM_SEGMENT", as_index=False)
        .agg(CUSTOMERS=("CUSTOMER_ID", "count"))
        .sort_values("CUSTOMERS", ascending=False)
    )

    seg_domain = list(SEGMENT_COLORS.keys())
    seg_range = [SEGMENT_COLORS[s] for s in seg_domain]

    dist_chart = (
        alt.Chart(seg_counts)
        .mark_bar()
        .encode(
            x=alt.X("CUSTOMERS:Q", title="Number of Customers"),
            y=alt.Y("RFM_SEGMENT:N", sort="-x", title=""),
            color=alt.Color(
                "RFM_SEGMENT:N",
                scale=alt.Scale(domain=seg_domain, range=seg_range),
                legend=None,
            ),
            tooltip=["RFM_SEGMENT", "CUSTOMERS"],
        )
        .properties(height=350)
    )
    st.altair_chart(dist_chart, use_container_width=True)

    st.markdown("---")

    # Segment comparison table
    col_table, col_channel = st.columns(2)

    with col_table:
        st.markdown("### Segment Comparison")
        seg_stats = (
            df.groupby("RFM_SEGMENT", as_index=False)
            .agg(
                Customers=("CUSTOMER_ID", "count"),
                Avg_CLV=("CLV", "mean"),
                Avg_Spend=("TOTAL_SPEND", "mean"),
                Avg_Frequency=("FREQUENCY", "mean"),
                Avg_Recency=("RECENCY_DAYS", "mean"),
            )
            .sort_values("Avg_CLV", ascending=False)
        )
        seg_stats["Avg_CLV"] = seg_stats["Avg_CLV"].round(2)
        seg_stats["Avg_Spend"] = seg_stats["Avg_Spend"].round(2)
        seg_stats["Avg_Frequency"] = seg_stats["Avg_Frequency"].round(1)
        seg_stats["Avg_Recency"] = seg_stats["Avg_Recency"].round(1)
        st.dataframe(
            seg_stats,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Avg_CLV": st.column_config.NumberColumn("Avg CLV", format="$%.2f"),
                "Avg_Spend": st.column_config.NumberColumn("Avg Spend", format="$%.2f"),
            },
        )

    with col_channel:
        st.markdown("### Channel Preference by Segment")
        seg_chan = (
            df.groupby(["RFM_SEGMENT", "PREFERRED_CHANNEL"], as_index=False)
            .agg(COUNT=("CUSTOMER_ID", "count"))
        )
        chan_domain = list(CHANNEL_COLORS.keys())
        chan_range = [CHANNEL_COLORS[c] for c in chan_domain]

        chan_chart = (
            alt.Chart(seg_chan)
            .mark_bar()
            .encode(
                x=alt.X("COUNT:Q", title="Customers", stack="normalize"),
                y=alt.Y("RFM_SEGMENT:N", sort="-x", title=""),
                color=alt.Color(
                    "PREFERRED_CHANNEL:N",
                    scale=alt.Scale(domain=chan_domain, range=chan_range),
                    legend=alt.Legend(title="Channel"),
                ),
                tooltip=["RFM_SEGMENT", "PREFERRED_CHANNEL", "COUNT"],
            )
            .properties(height=350)
        )
        st.altair_chart(chan_chart, use_container_width=True)

    # Segment × Region heatmap
    st.markdown("### Segment × Region Distribution")
    seg_region = (
        df.groupby(["RFM_SEGMENT", "REGION"], as_index=False)
        .agg(COUNT=("CUSTOMER_ID", "count"))
    )
    heatmap = (
        alt.Chart(seg_region)
        .mark_rect()
        .encode(
            x=alt.X("REGION:N", title=""),
            y=alt.Y("RFM_SEGMENT:N", title=""),
            color=alt.Color(
                "COUNT:Q",
                scale=alt.Scale(scheme="reds"),
                legend=alt.Legend(title="Customers"),
            ),
            tooltip=["RFM_SEGMENT", "REGION", "COUNT"],
        )
        .properties(height=350)
    )
    text = heatmap.mark_text(baseline="middle", fontSize=12, fontWeight="bold").encode(
        text="COUNT:Q",
        color=alt.condition(
            alt.datum.COUNT > seg_region["COUNT"].median(),
            alt.value("white"),
            alt.value(UNIQLO_BLACK),
        ),
    )
    st.altair_chart((heatmap + text), use_container_width=True)


# ═════════════════════════════════════════════════════════════
# PAGE 6 — Data Validation
# ═════════════════════════════════════════════════════════════
elif page == "Data Validation":
    st.markdown("# Data Validation")

    # ── Metric Definitions + Current Filters ─────────────────
    col_metrics, col_filters = st.columns(2)

    with col_metrics:
        st.markdown("### Metric Definitions")
        metric_defs = pd.DataFrame({
            "Metric": [
                "Total Customers",
                "Total Transactions",
                "Total Products",
                "Total Stores",
                "Avg Orders/Customer",
                "Transaction Date Range",
            ],
            "Definition": [
                "Count of distinct customers in DIM_CUSTOMERS",
                "Count of rows in FACT_TRANSACTIONS",
                "Count of distinct products in DIM_PRODUCTS",
                "Count of distinct stores in DIM_STORES",
                "FACT_TRANSACTIONS rows / distinct customers",
                "MIN(TXN_DATE) to MAX(TXN_DATE) in FACT_TRANSACTIONS",
            ],
        })
        st.dataframe(metric_defs, use_container_width=True, hide_index=True)

    with col_filters:
        st.markdown("### Current Filters")
        filter_info = pd.DataFrame({
            "Filter": ["Database", "Schema", "Role", "Warehouse"],
            "Value": ["DEMO_DB", "UNQUE", "ACCOUNTADMIN", "DEMO_WH"],
        })
        st.dataframe(filter_info, use_container_width=True, hide_index=True)

    st.markdown("---")

    # ── Data Sources ─────────────────────────────────────────
    st.markdown("### Data Sources")

    @st.cache_data(ttl=600)
    def load_table_stats():
        return session.sql("""
            SELECT TABLE_NAME, ROW_COUNT, BYTES,
                   LAST_ALTERED AS LAST_UPDATED
            FROM DEMO_DB.INFORMATION_SCHEMA.TABLES
            WHERE TABLE_SCHEMA = 'UNQUE'
              AND TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_NAME
        """).to_pandas()

    @st.cache_data(ttl=600)
    def load_view_list():
        return session.sql("""
            SELECT TABLE_NAME AS VIEW_NAME, LAST_ALTERED AS LAST_UPDATED
            FROM DEMO_DB.INFORMATION_SCHEMA.TABLES
            WHERE TABLE_SCHEMA = 'UNQUE'
              AND TABLE_TYPE = 'VIEW'
            ORDER BY TABLE_NAME
        """).to_pandas()

    tables_df = load_table_stats()
    tables_df["SIZE_MB"] = (tables_df["BYTES"].fillna(0) / (1024 * 1024)).round(2)
    st.dataframe(
        tables_df[["TABLE_NAME", "ROW_COUNT", "SIZE_MB", "LAST_UPDATED"]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "ROW_COUNT": st.column_config.NumberColumn("Rows", format="%d"),
            "SIZE_MB": st.column_config.NumberColumn("Size (MB)", format="%.2f"),
        },
    )

    st.markdown("---")

    # ── Data Freshness ───────────────────────────────────────
    st.markdown("### Data Freshness")

    @st.cache_data(ttl=600)
    def load_freshness():
        return session.sql("""
            SELECT
                'FACT_TRANSACTIONS' AS SOURCE_TABLE,
                MAX(TXN_DATE) AS LATEST_DATE,
                DATEDIFF('day', MAX(TXN_DATE), CURRENT_DATE()) AS LATENCY_DAYS
            FROM DEMO_DB.UNQUE.FACT_TRANSACTIONS
            UNION ALL
            SELECT
                'V_WEATHER_SALES_CORRELATION',
                MAX(TXN_DATE),
                DATEDIFF('day', MAX(TXN_DATE), CURRENT_DATE())
            FROM DEMO_DB.UNQUE.V_WEATHER_SALES_CORRELATION
        """).to_pandas()

    freshness_df = load_freshness()
    freshness_df["Status"] = freshness_df["LATENCY_DAYS"].apply(
        lambda d: "🟢 Fresh" if d <= 2 else ("🟡 Stale" if d <= 7 else "🔴 Outdated")
    )
    st.dataframe(freshness_df, use_container_width=True, hide_index=True)

    st.caption("Data is refreshed with synthetic generation. Expected latency is ~0 days from load time.")

    st.markdown("---")

    # ── View Dependencies ────────────────────────────────────
    st.markdown("### View Dependencies")
    views_df = load_view_list()

    view_deps = pd.DataFrame({
        "View": [
            "V_CUSTOMER_360",
            "V_SALES_BY_REGION",
            "V_CHANNEL_MIX",
            "V_PRODUCT_PERFORMANCE",
            "V_WEATHER_SALES_CORRELATION",
        ],
        "Source Tables": [
            "FACT_TRANSACTIONS, DIM_CUSTOMERS, DIM_STORES",
            "FACT_TRANSACTIONS, DIM_STORES",
            "FACT_TRANSACTIONS, DIM_STORES",
            "FACT_TRANSACTIONS, DIM_PRODUCTS",
            "FACT_TRANSACTIONS, DIM_STORES, Weather Source (Marketplace)",
        ],
        "Refresh": ["On query", "On query", "On query", "On query", "On query"],
    })
    st.dataframe(view_deps, use_container_width=True, hide_index=True)

    st.markdown("---")

    # ── Row Count Validation ─────────────────────────────────
    st.markdown("### Row Count Validation")

    @st.cache_data(ttl=600)
    def load_row_counts():
        return session.sql("""
            SELECT 'DIM_CUSTOMERS' AS OBJECT, COUNT(*) AS ROW_COUNT FROM DEMO_DB.UNQUE.DIM_CUSTOMERS
            UNION ALL SELECT 'DIM_PRODUCTS', COUNT(*) FROM DEMO_DB.UNQUE.DIM_PRODUCTS
            UNION ALL SELECT 'DIM_STORES', COUNT(*) FROM DEMO_DB.UNQUE.DIM_STORES
            UNION ALL SELECT 'FACT_TRANSACTIONS', COUNT(*) FROM DEMO_DB.UNQUE.FACT_TRANSACTIONS
            UNION ALL SELECT 'V_CUSTOMER_360', COUNT(*) FROM DEMO_DB.UNQUE.V_CUSTOMER_360
            UNION ALL SELECT 'V_SALES_BY_REGION', COUNT(*) FROM DEMO_DB.UNQUE.V_SALES_BY_REGION
            UNION ALL SELECT 'V_CHANNEL_MIX', COUNT(*) FROM DEMO_DB.UNQUE.V_CHANNEL_MIX
            UNION ALL SELECT 'V_PRODUCT_PERFORMANCE', COUNT(*) FROM DEMO_DB.UNQUE.V_PRODUCT_PERFORMANCE
            UNION ALL SELECT 'V_WEATHER_SALES_CORRELATION', COUNT(*) FROM DEMO_DB.UNQUE.V_WEATHER_SALES_CORRELATION
            ORDER BY 1
        """).to_pandas()

    row_counts = load_row_counts()

    expected = {
        "DIM_CUSTOMERS": 10000,
        "DIM_PRODUCTS": 100,
        "DIM_STORES": 10,
        "FACT_TRANSACTIONS": 1000000,
    }
    row_counts["EXPECTED"] = row_counts["OBJECT"].map(expected).fillna(0).astype(int)
    row_counts["Status"] = row_counts.apply(
        lambda r: "✅ Match" if r["EXPECTED"] == 0 or r["ROW_COUNT"] == r["EXPECTED"] else "❌ Mismatch",
        axis=1,
    )
    st.dataframe(
        row_counts,
        use_container_width=True,
        hide_index=True,
        column_config={
            "ROW_COUNT": st.column_config.NumberColumn("Actual Rows", format="%d"),
            "EXPECTED": st.column_config.NumberColumn("Expected Rows", format="%d"),
        },
    )
