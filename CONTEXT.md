# UNIQUE Customer 360 CDP Demo — Build Context

## Overview
Lightweight Customer Data Platform (CDP) demo for **UNIQUE**, a global fashion retailer (case study from Snowflake Boot Camp March 2026). This demo is presented on **Day 3** of Boot Camp as a custom SE demo (25 min). The audience is Alex Hernandez (Dir. Digital Marketing) and David Moore (Sr. Mgr Data Architect).

---

## UNIQUE — Company Profile
- **Industry:** Global fashion retail (apparel)
- **Founded:** Japan, 1974
- **Revenue:** ~$13.65B (FY2023), +14.4% YoY — fastest growing among peers
- **Employees:** 30,000+
- **Stores:** 2,300+ across 3 regions
- **HQ:** Tokyo (global), New York (Americas), London (EMEA)
- **Brands:** Designs and produces own apparel (WARMTECH, ULDown, AIRist)
- **E-commerce:** ~18% of total sales, fastest growing channel

### Regional Revenue (FY2023)
| Region   | Revenue   | Profit    | Stores | Margin |
|----------|-----------|-----------|--------|--------|
| Asia     | $12,700M  | $1,857.5M | 2,146  | 15%    |
| Europe   | $616M     | $112.4M   | 109    | 18%    |
| Americas | $336M     | $58.8M    | 57     | 18%    |

### Comparable Companies
INDITEX (Zara), H&M, Gap, Limited Brands, PVH, Ralph Lauren, NEXT, American Eagle, Abercrombie & Fitch

---

## Key Personas
| Name              | Title                      | Notes |
|-------------------|----------------------------|-------|
| Leo Martin        | CIO                        | 8yr tenure, supply chain/warehouse automation background. Approved "Next Retail" phase 1. |
| Alex Hernandez    | Dir. Digital Marketing      | 3yr tenure, "Next Retail" marketing lead. Owns ad ops, SEO, email, personalization, media. |
| Stephanie Zeller  | CFO                        | 2yr tenure, owns FP&A, inventory strategy, real estate. Approved Next Retail phase 1. |
| David Moore       | Sr. Mgr Data Architect     | 3yr tenure, oversees data strategy/architecture. **Previous Databricks experience.** |

---

## UNIQUE's Pain Points & Current State

### Current Architecture
```
DATA SOURCES → DATA INTEGRATION → DATA PLATFORM → DATA CONSUMERS
                    Spark              Netezza          Power BI
                                    SQL Server         (500 users)
                                    (Data Marts)
```

### Technical Snapshot
- **Data Warehouse:** IBM Netezza (5 years, at capacity limits)
- **Overflow:** SQL Server data marts created due to Netezza capacity constraints
- **Transformations:** Spark (engineers love multi-language capabilities)
- **BI Tool:** Power BI (500 marketing, sales, finance users)
- **Cloud Journey:** Early stage, first cloud presence in **Azure East-US-2**
- **Business-impacting outages** recently due to capacity constraints

### Strategic Initiative: "Next Retail"
- Large-scale digital transformation project led by Accenture
- **Phase 1 focus:** Marketing personalization use case
- Fundamental data challenges must be addressed before advanced initiatives
- CIO (Leo) and CFO (Stephanie) approved phase 1 plan
- Competitor recently suffered a data breach (security is top of mind)

### Industry Goals
1. **Enhance Customer Experience** — unique in-store, superior service, expand loyalty/rewards, seamless omnichannel
2. **Drive Revenue Growth** — seamless cross-channel experience, grow omnichannel sales
3. **Improve Profit Margins** — optimize operations, improve supply chain efficiency, faster delivery
4. **Mitigate Risk** — manage operational risk, develop cyber resilience

### Value Drivers for the Deal
- Revenue Growth
- Cost Reduction
- Risk Mitigation

---

## Demo Strategy — How This Addresses UNIQUE's Needs

| UNIQUE Pain / Goal | How This Demo Addresses It |
|--------------------|---------------------------|
| Break down data silos | Multiple source systems (CRM, POS, Marketplace) unified in Snowflake — single platform |
| Enrich 1st party with 3rd party | Weather Source + IPinfo from Marketplace, zero-copy data sharing — no ETL needed |
| Move with agility | Snowpark transforms + Streamlit app built in Snowflake, no external tools required |
| Next Retail CDP | Customer 360 view with RFM segmentation, CLV, cross-channel behavior — all in one place |
| Databricks familiarity (David) | Snowpark provides multi-language (Python/SQL), familiar notebook experience |
| Power BI continuity | Snowflake connects natively to Power BI — no disruption to 500 existing users |
| Security concerns | Snowflake's governance, RBAC, encryption, data sharing without data movement |

---

## Marketplace Listings (Free)

### 1. Pelmorex Weather Source — Global Weather & Climate Data
- **Cost:** FREE, unlimited access
- **Data:** NOAA-based daily weather for 10 global cities (NYC, LA, Houston, Tokyo, Cape Town, Paris, Sydney, Sao Paulo, Mexico City, Calgary)
- **Coverage:** 2-year rolling history + 15-day forecast + climatology
- **Demo value:** Correlate weather to foot traffic and retail sales. Classic "enrich 1st party with 3rd party" story. Covers Americas, EMEA, APAC cities naturally.

### 2. IPinfo — IP Geolocation Sample
- **Cost:** FREE
- **Data:** IP-to-location mapping for online/e-commerce channel enrichment
- **Demo value:** Enrich online order data with geolocation — shows multi-channel data enrichment + fraud detection signals

---

## Data Model (Synthetic — Star Schema)

### Database/Schema
- **Database:** `UNIQUE_CDP`
- **Schema:** `UNIQUE_CDP.ANALYTICS`

### Dimension Tables

**DIM_CUSTOMERS**
| Column | Type | Notes |
|--------|------|-------|
| customer_id | INT | PK, auto-increment |
| first_name | VARCHAR | |
| last_name | VARCHAR | |
| email | VARCHAR | |
| gender | VARCHAR | M/F/Non-binary |
| age | INT | 18-75 |
| loyalty_tier | VARCHAR | Bronze/Silver/Gold/Platinum |
| first_purchase_date | DATE | 2-year range |
| country | VARCHAR | |
| region | VARCHAR | Americas/EMEA/APAC |

**DIM_PRODUCTS**
| Column | Type | Notes |
|--------|------|-------|
| product_id | INT | PK |
| sku | VARCHAR | |
| product_name | VARCHAR | |
| category | VARCHAR | Outerwear/Tops/Bottoms/Innerwear/Accessories |
| subcategory | VARCHAR | e.g., WARMTECH, ULDown, AIRist |
| unit_price | DECIMAL | |
| brand | VARCHAR | UNIQUE brand names |

**DIM_STORES**
| Column | Type | Notes |
|--------|------|-------|
| store_id | INT | PK |
| store_name | VARCHAR | |
| city | VARCHAR | Must include the 10 Weather Source cities |
| country | VARCHAR | |
| region | VARCHAR | Americas/EMEA/APAC |
| lat | DECIMAL | For geo visualizations |
| lon | DECIMAL | |
| store_type | VARCHAR | Flagship/Standard/Outlet |

### Fact Table

**FACT_TRANSACTIONS**
| Column | Type | Notes |
|--------|------|-------|
| txn_id | INT | PK |
| customer_id | INT | FK → DIM_CUSTOMERS |
| product_id | INT | FK → DIM_PRODUCTS |
| store_id | INT | FK → DIM_STORES |
| txn_date | DATE | 2-year range |
| qty | INT | 1-10 |
| unit_price | DECIMAL | From product at time of sale |
| total_amount | DECIMAL | qty * unit_price |
| channel | VARCHAR | retail/online/mobile |
| payment_method | VARCHAR | credit/debit/cash/digital_wallet |

### Data Volume Targets
- ~50K customers
- ~200 products
- ~30 stores (across 10+ cities, 3 regions)
- ~500K-1M transactions (2-year window)

---

## Views (for Streamlit Dashboard)

### V_CUSTOMER_360
Full customer profile with:
- RFM scores (Recency, Frequency, Monetary)
- Customer Lifetime Value (CLV)
- Preferred channel
- Loyalty tier
- Total orders, avg order value
- First/last purchase dates

### V_SALES_BY_REGION
Revenue rollup by Americas/EMEA/APAC with:
- Daily/weekly/monthly time trends
- YoY comparisons
- Channel breakdown per region

### V_WEATHER_SALES_CORRELATION
Join Weather Source data to daily store sales by city:
- Temperature, precipitation, conditions
- Daily sales totals per store/city
- Correlation analysis ready
- **This is the key "3rd party enrichment breaking silos" view**

### V_CHANNEL_MIX
- Retail vs online vs mobile breakdown by region
- Trend over time (showing digital growth)

### V_PRODUCT_PERFORMANCE
- Top products by revenue/units
- Category affinity by customer segment
- Seasonal patterns

---

## Snowpark Transformations (Python)

### RFM Segmentation
- **Recency:** Days since last purchase
- **Frequency:** Total number of orders
- **Monetary:** Total spend
- Score each 1-5, create composite segment (e.g., "Champions", "At Risk", "Hibernating")

### Customer Lifetime Value (CLV)
- Simple CLV = Avg Order Value * Purchase Frequency * Customer Lifespan
- Segment customers into value tiers

---

## Streamlit Dashboard Pages

1. **Customer 360 Overview** — Search/filter individual customers, show profile + RFM + CLV + purchase history
2. **Regional KPIs** — Revenue by Americas/EMEA/APAC, channel mix, store performance map
3. **Weather x Sales Correlation** — Side-by-side weather and sales charts by city, correlation metrics
4. **Product Performance** — Top products, category trends, seasonal patterns
5. **Segmentation** — RFM segment distribution, segment drill-downs, loyalty tier analysis

---

## Demo Flow (25 minutes)

| # | Section | Time | What to Show |
|---|---------|------|--------------|
| 1 | The Problem | 2 min | Data silos across Netezza/SQL Server/Spark. Reference UNIQUE's known architecture diagram. |
| 2 | Marketplace | 3 min | Install Weather Source live, show zero-copy sharing, explain no ETL needed. |
| 3 | Data Model | 3 min | Walk through star schema in Snowsight — tables, relationships, data quality. |
| 4 | Snowpark | 5 min | Show RFM segmentation notebook/script, CLV calculation. Highlight Python + SQL flexibility (for David's Spark background). |
| 5 | Streamlit Dashboard | 7 min | Customer 360 lookup, regional KPIs, weather correlation chart, product performance. |
| 6 | AI Teaser | 3 min | Cortex/Snowflake Intelligence — natural language query against the CDP data. |
| 7 | Tie Back | 2 min | Map demo to UNIQUE's "Next Retail" goals and future state architecture. |

---

## Snowflake Account Info
- **Account:** SFSENORTHAMERICA-MSOUKUP_AWS1
- **User:** MSOUKUP
- **Role:** ACCOUNTADMIN
- **Warehouse:** DEMO_WH
- **Target Database:** UNIQUE_CDP
- **Target Schema:** UNIQUE_CDP.ANALYTICS

---

## Build Checklist
- [ ] Create database and schema (`UNIQUE_CDP.ANALYTICS`)
- [ ] Install Marketplace listings (Weather Source, IPinfo)
- [ ] Generate synthetic DIM_CUSTOMERS data
- [ ] Generate synthetic DIM_PRODUCTS data
- [ ] Generate synthetic DIM_STORES data
- [ ] Generate synthetic FACT_TRANSACTIONS data
- [ ] Create V_CUSTOMER_360 view
- [ ] Create V_SALES_BY_REGION view
- [ ] Create V_WEATHER_SALES_CORRELATION view
- [ ] Create V_CHANNEL_MIX view
- [ ] Create V_PRODUCT_PERFORMANCE view
- [ ] Build Snowpark RFM segmentation script
- [ ] Build Snowpark CLV calculation script
- [ ] Build Streamlit app (5 pages)
- [ ] Set up Cortex/Intelligence teaser
- [ ] End-to-end test run
- [ ] Practice demo timing (25 min)

---

## Key Talking Points for David Moore (Data Architect)
- Snowpark = familiar Spark-like experience with Python/Scala/Java
- No data movement — compute pushes down to Snowflake engine
- Marketplace = zero-copy data sharing, no ETL pipelines to maintain
- Native governance (RBAC, masking, row access policies) vs. Netezza limitations
- Azure East-US-2 compatible — Snowflake runs on Azure

## Key Talking Points for Alex Hernandez (Digital Marketing)
- Customer 360 = single source of truth for marketing personalization
- RFM segmentation enables targeted campaigns (email, push, SMS)
- Weather correlation = demand forecasting for inventory + promos
- Channel mix visibility = optimize digital spend by region
- Streamlit dashboards = self-service, no waiting for IT

---

## Grading Rubric (Boot Camp Demo — Day 3)
SE has **25 min** for demo. Graded on:
1. **Overall Delivery** — well-articulated, practiced, passionate
2. **Features & Advantages** — highlight features without feature dumping
3. **SE Demo** — core demo connects back to UNIQUE business case
4. **Be Conversational** — solicit feedback, check for understanding
5. **Storytelling** — use customer's language, make demo relevant
6. **Clear Relevance** — clear on why this demo solves their challenges
