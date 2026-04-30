"""
UNIQUE Customer 360 CDP — Streamlit App
3-page app: Overview, Customer 360, Segment Product Mix
Powered by Snowpark views in DEMO_DB.UNQUE.
"""

import streamlit as st
import altair as alt
import pandas as pd

# ── Page config ─────────────────────────────────────────────
st.set_page_config(
    page_title="UNIQUE — Customer 360 CDP",
    page_icon=":material/person_search:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Theme CSS ───────────────────────────────────────────────
THEME_CSS = """
<style>
    .stApp { background-color: #FFFFFF; color: #1A1A1A; }
    section[data-testid="stSidebar"] {
        background-color: #1A1A1A !important;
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
    h1, .stMarkdown h1 { color: #FF0000 !important; font-weight: 700; }
    h2, h3, .stMarkdown h2, .stMarkdown h3 { color: #1A1A1A !important; font-weight: 600; }
    [data-testid="stMetric"] {
        background-color: #F5F5F5;
        border-left: 4px solid #FF0000;
        padding: 12px 16px;
        border-radius: 4px;
    }
    [data-testid="stMetric"] label {
        color: #757575 !important; font-size: 0.85rem;
        text-transform: uppercase; letter-spacing: 0.5px;
    }
    [data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #1A1A1A !important; font-weight: 700;
    }
    .stTabs [data-baseweb="tab"] { color: #757575; font-weight: 500; }
    .stTabs [aria-selected="true"] {
        color: #FF0000 !important; border-bottom-color: #FF0000 !important;
    }
    section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] label span,
    section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] label p {
        color: #FF0000 !important;
    }
</style>
"""
st.markdown(THEME_CSS, unsafe_allow_html=True)

# ── Color palette ───────────────────────────────────────────
UNIQLO_RED = "#FF0000"
UNIQLO_DARK_RED = "#C00000"
UNIQLO_BLACK = "#1A1A1A"
UNIQLO_GRAY = "#757575"

SEGMENT_COLORS = {
    "Champions": "#FF0000",
    "Loyal": "#C00000",
    "Recent Customers": "#D4A574",
    "Potential Loyalist": "#8B0000",
    "Promising": "#E8C9A0",
    "At Risk": "#FF4444",
    "Cant Lose": "#C8956C",
    "Hibernating": "#757575",
    "Need Attention": "#B8835A",
}

CATEGORY_COLORS = {
    "Outerwear": "#FF0000",
    "Bottoms": "#C00000",
    "Tops": "#D4A574",
    "Innerwear": "#8B0000",
    "Accessories": "#E8C9A0",
}

SEGMENT_ORDER = [
    "Champions", "Loyal", "Potential Loyalist", "Promising",
    "Recent Customers", "Need Attention", "At Risk", "Cant Lose", "Hibernating",
]

SEGMENT_BADGE_COLORS = {
    "Champions": "red",
    "Loyal": "red",
    "Potential Loyalist": "orange",
    "Promising": "orange",
    "Recent Customers": "blue",
    "Need Attention": "orange",
    "At Risk": "red",
    "Cant Lose": "red",
    "Hibernating": "gray",
}

# ── Snowflake connection ────────────────────────────────────
from snowflake.snowpark import Session


@st.cache_resource
def get_session():
    session = Session.builder.configs({"connection_name": "MSOUKUP_AWS1"}).create()
    session.sql("USE DATABASE DEMO_DB").collect()
    session.sql("USE SCHEMA UNQUE").collect()
    return session


session = get_session()


# ── Data loaders ────────────────────────────────────────────
@st.cache_data(ttl=600)
def load_customer_360():
    return session.table("V_CUSTOMER_360").to_pandas()


@st.cache_data(ttl=600)
def load_segment_product_mix():
    return session.table("V_SEGMENT_PRODUCT_MIX").to_pandas()


@st.cache_data(ttl=600)
def load_customer_purchases(_customer_id: int):
    return session.sql(f"""
        SELECT f.TXN_DATE, p.PRODUCT_NAME, p.CATEGORY, p.SUBCATEGORY,
               f.QTY, f.TOTAL_AMOUNT, f.CHANNEL
        FROM FACT_TRANSACTIONS f
        JOIN DIM_PRODUCTS p ON f.PRODUCT_ID = p.PRODUCT_ID
        WHERE f.CUSTOMER_ID = {int(_customer_id)}
        ORDER BY f.TXN_DATE DESC
        LIMIT 25
    """).to_pandas()


@st.cache_data(ttl=600)
def load_customer_category_spend(_customer_id: int):
    return session.sql(f"""
        SELECT p.CATEGORY, p.PRODUCT_NAME,
               SUM(f.QTY) AS TOTAL_QTY,
               SUM(f.TOTAL_AMOUNT) AS TOTAL_SPEND
        FROM FACT_TRANSACTIONS f
        JOIN DIM_PRODUCTS p ON f.PRODUCT_ID = p.PRODUCT_ID
        WHERE f.CUSTOMER_ID = {int(_customer_id)}
        GROUP BY 1, 2
        ORDER BY TOTAL_SPEND DESC
    """).to_pandas()


# ── Sidebar navigation ─────────────────────────────────────
with st.sidebar:
    st.markdown("# UNIQUE")
    st.markdown("**Customer 360 CDP**")
    st.markdown("---")
    page = st.radio(
        "Navigate",
        ["Overview", "Customer 360", "Segment product mix"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.caption("Powered by Snowflake + Snowpark")


# ═════════════════════════════════════════════════════════════
# PAGE 1 — Overview
# ═════════════════════════════════════════════════════════════
if page == "Overview":
    st.markdown("# CDP overview")

    df = load_customer_360()

    # KPI row
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total customers", f"{len(df):,}")
    k2.metric("RFM segments", f"{df['RFM_SEGMENT'].nunique()}")
    k3.metric("Avg CLV", f"${df['CLV'].mean():,.0f}")
    k4.metric("Avg spend", f"${df['TOTAL_SPEND'].mean():,.0f}")

    st.markdown("---")

    # Segment distribution
    col_dist, col_stats = st.columns([1, 1])

    with col_dist:
        st.markdown("### Segment distribution")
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
                x=alt.X("CUSTOMERS:Q", title="Customers"),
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

    with col_stats:
        st.markdown("### Segment comparison")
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
        seg_stats["Avg_CLV"] = seg_stats["Avg_CLV"].round(0)
        seg_stats["Avg_Spend"] = seg_stats["Avg_Spend"].round(0)
        seg_stats["Avg_Frequency"] = seg_stats["Avg_Frequency"].round(1)
        seg_stats["Avg_Recency"] = seg_stats["Avg_Recency"].round(0)
        st.dataframe(
            seg_stats,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Avg_CLV": st.column_config.NumberColumn("Avg CLV", format="$%.0f"),
                "Avg_Spend": st.column_config.NumberColumn("Avg spend", format="$%.0f"),
                "Avg_Frequency": st.column_config.NumberColumn("Avg orders"),
                "Avg_Recency": st.column_config.NumberColumn("Avg recency (days)", format="%.0f"),
            },
        )

    st.markdown("---")

    # Segment x Region heatmap
    st.markdown("### Segment x Region")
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
            color=alt.Color("COUNT:Q", scale=alt.Scale(scheme="reds"), legend=alt.Legend(title="Customers")),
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
# PAGE 2 — Customer 360
# ═════════════════════════════════════════════════════════════
elif page == "Customer 360":
    st.markdown("# Customer 360")

    df = load_customer_360()

    # Filters
    col_seg, col_cust = st.columns([1, 2])
    with col_seg:
        segments = ["All"] + sorted(df["RFM_SEGMENT"].unique().tolist())
        seg_filter = st.selectbox("Filter by segment", segments)

    filtered = df.copy()
    if seg_filter != "All":
        filtered = filtered[filtered["RFM_SEGMENT"] == seg_filter]

    with col_cust:
        customer_ids = sorted(filtered["CUSTOMER_ID"].unique().tolist())
        selected_id = st.selectbox("Select customer", customer_ids)

    st.caption(f"{len(filtered):,} customers in segment")

    cust = filtered[filtered["CUSTOMER_ID"] == selected_id].iloc[0]

    st.markdown("---")

    # Profile card
    st.markdown("### Customer profile")
    profile_left, profile_right = st.columns([2, 1])
    with profile_left:
        st.markdown(f"**{cust['FIRST_NAME']} {cust['LAST_NAME']}**")
        st.markdown(f"{cust['EMAIL']}")
        city_display = cust["CITY_NAME"].replace("_", " ").title()
        st.markdown(f"{cust['PHONE']}  ·  {city_display}, {cust['COUNTRY_CODE']}  ·  {cust['REGION']}")
        st.markdown(f"Signed up: {str(cust['SIGNUP_DATE'])[:10]}")
    with profile_right:
        badge_color = SEGMENT_BADGE_COLORS.get(cust["RFM_SEGMENT"], "gray")
        st.badge(cust["RFM_SEGMENT"], color=badge_color)
        st.markdown(f"Preferred channel: **{cust['PREFERRED_CHANNEL']}**")

    # KPI row
    st.markdown("---")
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total spend", f"${cust['TOTAL_SPEND']:,.2f}")
    k2.metric("CLV", f"${cust['CLV']:,.2f}")
    k3.metric("Orders", f"{cust['FREQUENCY']:,}")
    k4.metric("Avg order", f"${cust['AVG_ORDER_VALUE']:,.2f}")
    k5.metric("Recency", f"{cust['RECENCY_DAYS']} days")

    # RFM scores
    st.markdown("### RFM scores")
    r1, r2, r3 = st.columns(3)
    r1.metric("Recency (R)", f"{cust['R_SCORE']} / 5")
    r1.caption(f"{cust['RECENCY_DAYS']} days since last purchase")
    r2.metric("Frequency (F)", f"{cust['F_SCORE']} / 5")
    r2.caption(f"{cust['FREQUENCY']:,} orders lifetime")
    r3.metric("Monetary (M)", f"{cust['M_SCORE']} / 5")
    r3.caption(f"${cust['TOTAL_SPEND']:,.2f} total spend")

    st.markdown("---")

    # Purchase history + product mix
    col_history, col_mix = st.columns([3, 2])

    with col_history:
        st.markdown("### Recent purchases")
        purchases = load_customer_purchases(int(selected_id))
        if len(purchases) > 0:
            st.dataframe(
                purchases,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "TXN_DATE": st.column_config.DateColumn("Date"),
                    "TOTAL_AMOUNT": st.column_config.NumberColumn("Amount", format="$%.2f"),
                    "QTY": st.column_config.NumberColumn("Qty"),
                },
            )
        else:
            st.caption("No transactions found.")

    with col_mix:
        st.markdown("### Personal product mix")
        cat_spend = load_customer_category_spend(int(selected_id))
        if len(cat_spend) > 0:
            # Category breakdown
            cat_agg = cat_spend.groupby("CATEGORY", as_index=False)["TOTAL_SPEND"].sum().sort_values("TOTAL_SPEND", ascending=False)

            cat_domain = list(CATEGORY_COLORS.keys())
            cat_range = [CATEGORY_COLORS[c] for c in cat_domain]

            cat_chart = (
                alt.Chart(cat_agg)
                .mark_bar()
                .encode(
                    x=alt.X("TOTAL_SPEND:Q", title="Spend ($)", axis=alt.Axis(format="$,.0f")),
                    y=alt.Y("CATEGORY:N", sort="-x", title=""),
                    color=alt.Color(
                        "CATEGORY:N",
                        scale=alt.Scale(domain=cat_domain, range=cat_range),
                        legend=None,
                    ),
                    tooltip=["CATEGORY", alt.Tooltip("TOTAL_SPEND:Q", format="$,.2f")],
                )
                .properties(height=200)
            )
            st.altair_chart(cat_chart, use_container_width=True)

            # Top 5 products
            st.markdown("**Top 5 products**")
            top5 = cat_spend.head(5)
            st.dataframe(
                top5[["PRODUCT_NAME", "CATEGORY", "TOTAL_QTY", "TOTAL_SPEND"]],
                use_container_width=True,
                hide_index=True,
                column_config={
                    "TOTAL_SPEND": st.column_config.NumberColumn("Spend", format="$%.2f"),
                    "TOTAL_QTY": st.column_config.NumberColumn("Units"),
                },
            )
        else:
            st.caption("No purchase data.")


# ═════════════════════════════════════════════════════════════
# PAGE 3 — Segment Product Mix
# ═════════════════════════════════════════════════════════════
elif page == "Segment product mix":
    st.markdown("# Segment product mix")
    st.caption("Which product categories and products perform well within each RFM segment")

    mix_df = load_segment_product_mix()
    c360 = load_customer_360()

    # Segment selector
    available_segments = sorted(mix_df["RFM_SEGMENT"].unique().tolist())
    selected_segment = st.segmented_control(
        "Segment", ["All"] + available_segments, default="All"
    )

    if selected_segment and selected_segment != "All":
        seg_mix = mix_df[mix_df["RFM_SEGMENT"] == selected_segment]
        seg_customers = c360[c360["RFM_SEGMENT"] == selected_segment]
    else:
        seg_mix = mix_df
        seg_customers = c360

    # KPIs for selected segment
    seg_rev = seg_mix["TOTAL_REV"].sum()
    seg_buyers = seg_customers["CUSTOMER_ID"].nunique()
    seg_avg_spend = seg_customers["TOTAL_SPEND"].mean() if len(seg_customers) > 0 else 0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Segment revenue", f"${seg_rev:,.0f}")
    k2.metric("Customers", f"{seg_buyers:,}")
    k3.metric("Avg spend / customer", f"${seg_avg_spend:,.0f}")
    k4.metric("Products purchased", f"{seg_mix['PRODUCT_ID'].nunique():,}")

    st.markdown("---")

    # Category revenue share (stacked bar, normalized)
    col_share, col_top = st.columns([1, 1])

    with col_share:
        st.markdown("### Category revenue share")
        if selected_segment and selected_segment != "All":
            # Single segment — show category breakdown
            cat_rev = (
                seg_mix.groupby("CATEGORY", as_index=False)["TOTAL_REV"]
                .sum()
                .sort_values("TOTAL_REV", ascending=False)
            )
            cat_rev["PCT"] = (cat_rev["TOTAL_REV"] / cat_rev["TOTAL_REV"].sum() * 100).round(1)

            cat_domain = list(CATEGORY_COLORS.keys())
            cat_range = [CATEGORY_COLORS[c] for c in cat_domain]

            share_chart = (
                alt.Chart(cat_rev)
                .mark_bar()
                .encode(
                    x=alt.X("TOTAL_REV:Q", title="Revenue ($)", axis=alt.Axis(format="$,.0f")),
                    y=alt.Y("CATEGORY:N", sort="-x", title=""),
                    color=alt.Color(
                        "CATEGORY:N",
                        scale=alt.Scale(domain=cat_domain, range=cat_range),
                        legend=None,
                    ),
                    tooltip=["CATEGORY", alt.Tooltip("TOTAL_REV:Q", format="$,.0f"), alt.Tooltip("PCT:Q", format=".1f", title="% of segment")],
                )
                .properties(height=250)
            )
            st.altair_chart(share_chart, use_container_width=True)
        else:
            # All segments — normalized stacked bar
            cat_seg = (
                mix_df.groupby(["RFM_SEGMENT", "CATEGORY"], as_index=False)["TOTAL_REV"].sum()
            )
            cat_domain = list(CATEGORY_COLORS.keys())
            cat_range = [CATEGORY_COLORS[c] for c in cat_domain]

            stacked_chart = (
                alt.Chart(cat_seg)
                .mark_bar()
                .encode(
                    x=alt.X("TOTAL_REV:Q", title="Revenue ($)", stack="normalize", axis=alt.Axis(format=".0%")),
                    y=alt.Y("RFM_SEGMENT:N", sort=SEGMENT_ORDER, title=""),
                    color=alt.Color(
                        "CATEGORY:N",
                        scale=alt.Scale(domain=cat_domain, range=cat_range),
                        legend=alt.Legend(title="Category"),
                    ),
                    tooltip=["RFM_SEGMENT", "CATEGORY", alt.Tooltip("TOTAL_REV:Q", format="$,.0f")],
                )
                .properties(height=350)
            )
            st.altair_chart(stacked_chart, use_container_width=True)

    with col_top:
        st.markdown("### Top 10 products")
        top_products = (
            seg_mix.groupby(["PRODUCT_NAME", "CATEGORY"], as_index=False)
            .agg({"TOTAL_REV": "sum", "UNIQUE_BUYERS": "sum", "TOTAL_UNITS": "sum"})
            .nlargest(10, "TOTAL_REV")
        )

        cat_domain = list(CATEGORY_COLORS.keys())
        cat_range = [CATEGORY_COLORS[c] for c in cat_domain]

        top_chart = (
            alt.Chart(top_products)
            .mark_bar()
            .encode(
                x=alt.X("TOTAL_REV:Q", title="Revenue ($)", axis=alt.Axis(format="$,.0f")),
                y=alt.Y("PRODUCT_NAME:N", sort="-x", title=""),
                color=alt.Color(
                    "CATEGORY:N",
                    scale=alt.Scale(domain=cat_domain, range=cat_range),
                    legend=alt.Legend(title="Category"),
                ),
                tooltip=[
                    "PRODUCT_NAME", "CATEGORY",
                    alt.Tooltip("TOTAL_REV:Q", format="$,.0f"),
                    alt.Tooltip("UNIQUE_BUYERS:Q", format=","),
                ],
            )
            .properties(height=350)
        )
        st.altair_chart(top_chart, use_container_width=True)

    st.markdown("---")

    # Subcategory breakdown + cross-segment heatmap
    col_sub, col_heat = st.columns([1, 1])

    with col_sub:
        st.markdown("### Subcategory breakdown")
        sub_rev = (
            seg_mix.groupby(["SUBCATEGORY", "CATEGORY"], as_index=False)["TOTAL_REV"]
            .sum()
            .sort_values("TOTAL_REV", ascending=False)
            .head(15)
        )

        cat_domain = list(CATEGORY_COLORS.keys())
        cat_range = [CATEGORY_COLORS[c] for c in cat_domain]

        sub_chart = (
            alt.Chart(sub_rev)
            .mark_bar()
            .encode(
                x=alt.X("TOTAL_REV:Q", title="Revenue ($)", axis=alt.Axis(format="$,.0f")),
                y=alt.Y("SUBCATEGORY:N", sort="-x", title=""),
                color=alt.Color(
                    "CATEGORY:N",
                    scale=alt.Scale(domain=cat_domain, range=cat_range),
                    legend=alt.Legend(title="Category"),
                ),
                tooltip=["SUBCATEGORY", "CATEGORY", alt.Tooltip("TOTAL_REV:Q", format="$,.0f")],
            )
            .properties(height=400)
        )
        st.altair_chart(sub_chart, use_container_width=True)

    with col_heat:
        st.markdown("### Category penetration by segment")
        st.caption("% of segment customers who bought from each category")

        # Compute penetration: unique_buyers per segment-category / total customers in segment
        seg_cat_buyers = (
            mix_df.groupby(["RFM_SEGMENT", "CATEGORY"], as_index=False)["UNIQUE_BUYERS"].sum()
        )
        seg_totals = c360.groupby("RFM_SEGMENT", as_index=False).agg(TOTAL_CUSTOMERS=("CUSTOMER_ID", "count"))
        penetration = seg_cat_buyers.merge(seg_totals, on="RFM_SEGMENT")
        penetration["PENETRATION_PCT"] = (penetration["UNIQUE_BUYERS"] / penetration["TOTAL_CUSTOMERS"] * 100).round(1)

        pen_heatmap = (
            alt.Chart(penetration)
            .mark_rect()
            .encode(
                x=alt.X("CATEGORY:N", title=""),
                y=alt.Y("RFM_SEGMENT:N", sort=SEGMENT_ORDER, title=""),
                color=alt.Color(
                    "PENETRATION_PCT:Q",
                    scale=alt.Scale(scheme="reds"),
                    legend=alt.Legend(title="% buyers"),
                ),
                tooltip=["RFM_SEGMENT", "CATEGORY", alt.Tooltip("PENETRATION_PCT:Q", format=".1f", title="Penetration %")],
            )
            .properties(height=400)
        )
        pen_text = pen_heatmap.mark_text(baseline="middle", fontSize=11, fontWeight="bold").encode(
            text=alt.Text("PENETRATION_PCT:Q", format=".0f"),
            color=alt.condition(
                alt.datum.PENETRATION_PCT > penetration["PENETRATION_PCT"].median(),
                alt.value("white"),
                alt.value(UNIQLO_BLACK),
            ),
        )
        st.altair_chart((pen_heatmap + pen_text), use_container_width=True)

    # Detail table
    st.markdown("---")
    st.markdown("### Product detail")
    detail = (
        seg_mix.groupby(
            ["PRODUCT_NAME", "CATEGORY", "SUBCATEGORY"], as_index=False
        )
        .agg({"TXN_COUNT": "sum", "TOTAL_UNITS": "sum", "TOTAL_REV": "sum", "UNIQUE_BUYERS": "sum"})
        .sort_values("TOTAL_REV", ascending=False)
    )
    st.dataframe(
        detail,
        use_container_width=True,
        hide_index=True,
        column_config={
            "TOTAL_REV": st.column_config.NumberColumn("Revenue", format="$%.2f"),
            "TXN_COUNT": st.column_config.NumberColumn("Transactions", format="%d"),
            "TOTAL_UNITS": st.column_config.NumberColumn("Units sold", format="%d"),
            "UNIQUE_BUYERS": st.column_config.NumberColumn("Unique buyers", format="%d"),
        },
    )
