USE ROLE ACCOUNTADMIN;
USE WAREHOUSE COMPUTE_WH;

CREATE OR REPLACE WAREHOUSE UNQUE_TRANSFORM_WH WITH
    WAREHOUSE_SIZE = 'MEDIUM'
    WAREHOUSE_TYPE = 'SNOWPARK-OPTIMIZED'
    AUTO_SUSPEND = 60
    AUTO_RESUME = TRUE;

CREATE OR REPLACE DATABASE DEMO_DB;
CREATE OR REPLACE SCHEMA DEMO_DB.UNQUE;
USE DATABASE DEMO_DB;
USE SCHEMA DEMO_DB.UNQUE;

-- Dimension table for stores, one per weather location
CREATE OR REPLACE TABLE DEMO_DB.UNQUE.DIM_STORES (
    STORE_ID        INT,
    STORE_NAME      VARCHAR(100),
    CITY_NAME       VARCHAR(50),
    COUNTRY_CODE    VARCHAR(10),
    LATITUDE_DEG    NUMBER(9,7),
    LONGITUDE_DEG   NUMBER(10,7)
);

INSERT INTO DEMO_DB.UNQUE.DIM_STORES (STORE_ID, STORE_NAME, CITY_NAME, COUNTRY_CODE, LATITUDE_DEG, LONGITUDE_DEG)
VALUES
    (1,  'Sydney Store',      'sydney',      'AU', -33.8688000, 151.2093000),
    (2,  'Sao Paulo Store',   'sao_paulo',   'BR', -23.5505000, -46.6333000),
    (3,  'Calgary Store',     'calgary',     'CA',  51.0447000, -114.0719000),
    (4,  'Paris Store',       'paris',       'FR',  48.8566000,   2.3522000),
    (5,  'Tokyo Store',       'tokyo',       'JP',  35.6895000, 139.6917000),
    (6,  'Mexico City Store', 'mexico_city', 'MX',  19.4326000, -99.1332000),
    (7,  'Houston Store',     'houston',     'US',  29.7604000, -95.3698000),
    (8,  'Los Angeles Store', 'los_angeles', 'US',  34.0522000, -118.2437000),
    (9,  'New York Store',    'new_york',    'US',  40.7128000, -74.0060000),
    (10, 'Cape Town Store',   'cape town',   'ZA', -33.9249000,  18.4232000);

-- Dimension table for customers (10,000 synthetic rows)
CREATE OR REPLACE TABLE DEMO_DB.UNQUE.DIM_CUSTOMERS AS
WITH first_names AS (
    SELECT column1 AS id, column2 AS name FROM (VALUES
        (1,'James'),(2,'Mary'),(3,'Robert'),(4,'Patricia'),(5,'John'),
        (6,'Jennifer'),(7,'Michael'),(8,'Linda'),(9,'David'),(10,'Elizabeth'),
        (11,'William'),(12,'Barbara'),(13,'Richard'),(14,'Susan'),(15,'Joseph'),
        (16,'Jessica'),(17,'Thomas'),(18,'Sarah'),(19,'Charles'),(20,'Karen')
    )
),
last_names AS (
    SELECT column1 AS id, column2 AS name FROM (VALUES
        (1,'Smith'),(2,'Johnson'),(3,'Williams'),(4,'Brown'),(5,'Jones'),
        (6,'Garcia'),(7,'Miller'),(8,'Davis'),(9,'Rodriguez'),(10,'Martinez'),
        (11,'Hernandez'),(12,'Lopez'),(13,'Gonzalez'),(14,'Wilson'),(15,'Anderson'),
        (16,'Thomas'),(17,'Taylor'),(18,'Moore'),(19,'Jackson'),(20,'Martin')
    )
),
domains AS (
    SELECT column1 AS id, column2 AS name FROM (VALUES
        (1,'gmail.com'),(2,'yahoo.com'),(3,'outlook.com'),(4,'hotmail.com'),(5,'mail.com')
    )
),
raw_data AS (
    SELECT
        ROW_NUMBER() OVER (ORDER BY SEQ4()) AS customer_id,
        UNIFORM(1, 20, RANDOM())  AS fn_id,
        UNIFORM(1, 20, RANDOM())  AS ln_id,
        UNIFORM(1, 5,  RANDOM())  AS dm_id,
        UNIFORM(1, 10, RANDOM())  AS store_id,
        DATEADD('day', -UNIFORM(0, 1095, RANDOM()), CURRENT_DATE()) AS signup_date
    FROM TABLE(GENERATOR(ROWCOUNT => 10000))
)
SELECT
    r.customer_id                                       AS CUSTOMER_ID,
    f.name                                              AS FIRST_NAME,
    l.name                                              AS LAST_NAME,
    LOWER(f.name || '.' || l.name || r.customer_id || '@' || d.name) AS EMAIL,
    '(' || LPAD(UNIFORM(200,999,RANDOM())::STRING,3,'0') || ') '
        || LPAD(UNIFORM(100,999,RANDOM())::STRING,3,'0') || '-'
        || LPAD(UNIFORM(1000,9999,RANDOM())::STRING,4,'0')           AS PHONE,
    r.store_id                                          AS STORE_ID,
    r.signup_date                                       AS SIGNUP_DATE
FROM raw_data r
JOIN first_names f ON r.fn_id = f.id
JOIN last_names  l ON r.ln_id = l.id
JOIN domains     d ON r.dm_id = d.id;

-- Dimension table for products (~100 real Uniqlo products)
CREATE OR REPLACE TABLE DEMO_DB.UNQUE.DIM_PRODUCTS (
    PRODUCT_ID   INT,
    SKU          VARCHAR(20),
    PRODUCT_NAME VARCHAR(200),
    CATEGORY     VARCHAR(50),
    SUBCATEGORY  VARCHAR(50),
    UNIT_PRICE   DECIMAL(10,2),
    BRAND        VARCHAR(50)
);

INSERT INTO DEMO_DB.UNQUE.DIM_PRODUCTS VALUES
-- ===== OUTERWEAR (20 products) =====
(1,  'UNQ-0001', 'PUFFTECH Parka',                          'Outerwear', 'PUFFTECH',          89.90, 'UNIQUE'),
(2,  'UNQ-0002', 'PUFFTECH Jacket',                         'Outerwear', 'PUFFTECH',          69.90, 'UNIQUE'),
(3,  'UNQ-0003', 'PUFFTECH Vest',                           'Outerwear', 'PUFFTECH',          29.90, 'UNIQUE'),
(4,  'UNQ-0004', 'PUFFTECH Jacket Non Quilted',             'Outerwear', 'PUFFTECH',          49.90, 'UNIQUE'),
(5,  'UNQ-0005', 'PUFFTECH Seamless Vest',                  'Outerwear', 'PUFFTECH',          29.90, 'UNIQUE'),
(6,  'UNQ-0006', 'Ultra Light Down Jacket',                 'Outerwear', 'Ultra Light Down',  29.90, 'UNIQUE'),
(7,  'UNQ-0007', 'Seamless Down Parka',                     'Outerwear', 'Ultra Light Down', 149.90, 'UNIQUE'),
(8,  'UNQ-0008', 'Seamless Down Short Jacket',              'Outerwear', 'Ultra Light Down',  49.90, 'UNIQUE'),
(9,  'UNQ-0009', 'Seamless Down Short Coat',                'Outerwear', 'Ultra Light Down', 149.90, 'UNIQUE'),
(10, 'UNQ-0010', 'Hybrid Down Parka',                       'Outerwear', 'Ultra Light Down',  99.90, 'UNIQUE'),
(11, 'UNQ-0011', 'BLOCKTECH Parka',                         'Outerwear', 'BLOCKTECH',         89.90, 'UNIQUE'),
(12, 'UNQ-0012', 'BLOCKTECH Coat',                          'Outerwear', 'BLOCKTECH',         79.90, 'UNIQUE'),
(13, 'UNQ-0013', 'Fleece Full-Zip Jacket',                  'Outerwear', 'Fleece',            39.90, 'UNIQUE'),
(14, 'UNQ-0014', 'Fleece Full-Zip Jacket Color Block',      'Outerwear', 'Fleece',            39.90, 'UNIQUE'),
(15, 'UNQ-0015', 'Fluffy Yarn Fleece Full-Zip Jacket',      'Outerwear', 'Fleece',            29.90, 'UNIQUE'),
(16, 'UNQ-0016', 'Knitted Fleece Full-Zip Jacket',          'Outerwear', 'Fleece',            39.90, 'UNIQUE'),
(17, 'UNQ-0017', 'Harrington Jacket',                       'Outerwear', 'Jackets',           59.90, 'UNIQUE'),
(18, 'UNQ-0018', 'Utility Short Coat',                      'Outerwear', 'Jackets',           79.90, 'UNIQUE'),
(19, 'UNQ-0019', 'Barn Short Jacket Denim',                 'Outerwear', 'Jackets',           69.90, 'UNIQUE'),
(20, 'UNQ-0020', 'Seamless Down Short Jacket Checked',      'Outerwear', 'Ultra Light Down',  49.90, 'UNIQUE'),

-- ===== TOPS (30 products) =====
(21, 'UNQ-0021', 'AIRism Cotton Oversized T-Shirt Half-Sleeve','Tops',  'AIRism',            24.90, 'UNIQUE'),
(22, 'UNQ-0022', 'AIRism Cotton T-Shirt Long Sleeve',       'Tops',     'AIRism',            29.90, 'UNIQUE'),
(23, 'UNQ-0023', 'AIRism Cotton T-Shirt',                   'Tops',     'AIRism',            14.90, 'UNIQUE'),
(24, 'UNQ-0024', 'AIRism Crew Neck T-Shirt',                'Tops',     'AIRism',            14.90, 'UNIQUE'),
(25, 'UNQ-0025', 'AIRism Cotton Oversized Striped T-Shirt', 'Tops',     'AIRism',            24.90, 'UNIQUE'),
(26, 'UNQ-0026', 'AIRism Relaxed T-Shirt',                  'Tops',     'AIRism',            19.90, 'UNIQUE'),
(27, 'UNQ-0027', 'AIRism Relaxed V-Neck T-Shirt 2 Way',    'Tops',     'AIRism',            19.90, 'UNIQUE'),
(28, 'UNQ-0028', 'AIRism Cotton Pique Polo Shirt',          'Tops',     'AIRism',            29.90, 'UNIQUE'),
(29, 'UNQ-0029', 'AIRism Cotton Striped T-Shirt',           'Tops',     'AIRism',            24.90, 'UNIQUE'),
(30, 'UNQ-0030', 'SUPIMA Cotton T-Shirt',                   'Tops',     'Supima Cotton',     24.90, 'UNIQUE'),
(31, 'UNQ-0031', 'SUPIMA Cotton V-Neck T-Shirt',            'Tops',     'Supima Cotton',     24.90, 'UNIQUE'),
(32, 'UNQ-0032', 'Crew Neck T-Shirt',                       'Tops',     'Supima Cotton',     24.90, 'UNIQUE'),
(33, 'UNQ-0033', 'V-Neck T-Shirt',                          'Tops',     'Supima Cotton',     24.90, 'UNIQUE'),
(34, 'UNQ-0034', 'DRY Color T-Shirt',                       'Tops',     'DRY-EX',             7.90, 'UNIQUE'),
(35, 'UNQ-0035', 'DRY-EX T-Shirt',                          'Tops',     'DRY-EX',            24.90, 'UNIQUE'),
(36, 'UNQ-0036', 'DRY-EX T-Shirt Patterned',               'Tops',     'DRY-EX',            24.90, 'UNIQUE'),
(37, 'UNQ-0037', 'DRY V-Neck T-Shirt',                      'Tops',     'DRY-EX',             7.90, 'UNIQUE'),
(38, 'UNQ-0038', 'DRY-EX Polo Shirt Pattern',               'Tops',     'DRY-EX',            29.90, 'UNIQUE'),
(39, 'UNQ-0039', 'DRY-EX UV Protection Full-Zip Hoodie',    'Tops',     'DRY-EX',            29.90, 'UNIQUE'),
(40, 'UNQ-0040', 'DRY Waffle Henley T-Shirt',               'Tops',     'DRY-EX',            24.90, 'UNIQUE'),
(41, 'UNQ-0041', 'DRY Waffle T-Shirt',                      'Tops',     'DRY-EX',            24.90, 'UNIQUE'),
(42, 'UNQ-0042', 'Oxford Oversized Shirt',                   'Tops',     'Oxford',            49.90, 'UNIQUE'),
(43, 'UNQ-0043', 'Oxford Slim Shirt',                        'Tops',     'Oxford',            49.90, 'UNIQUE'),
(44, 'UNQ-0044', 'Oxford Oversized Shirt Striped',           'Tops',     'Oxford',            49.90, 'UNIQUE'),
(45, 'UNQ-0045', 'Oxford Slim Shirt Striped',                'Tops',     'Oxford',            49.90, 'UNIQUE'),
(46, 'UNQ-0046', 'Sweat Oversized Pullover Hoodie',         'Tops',     'Sweatshirts',       49.90, 'UNIQUE'),
(47, 'UNQ-0047', 'Sweat Oversized Full-Zip Hoodie',         'Tops',     'Sweatshirts',       59.90, 'UNIQUE'),
(48, 'UNQ-0048', 'Sweat Full-Zip Hoodie',                   'Tops',     'Sweatshirts',       49.90, 'UNIQUE'),
(49, 'UNQ-0049', 'Sweat Pullover Hoodie',                   'Tops',     'Sweatshirts',       49.90, 'UNIQUE'),
(50, 'UNQ-0050', 'Oversized Sweatshirt',                    'Tops',     'Sweatshirts',       49.90, 'UNIQUE'),

-- ===== BOTTOMS (25 products) =====
(51, 'UNQ-0051', 'Baggy Jeans',                             'Bottoms',  'EZY Jeans',         59.90, 'UNIQUE'),
(52, 'UNQ-0052', 'Barrel Jeans',                            'Bottoms',  'EZY Jeans',         49.90, 'UNIQUE'),
(53, 'UNQ-0053', 'Wide Straight Jeans',                     'Bottoms',  'EZY Jeans',         59.90, 'UNIQUE'),
(54, 'UNQ-0054', 'Straight Jeans',                          'Bottoms',  'EZY Jeans',         59.90, 'UNIQUE'),
(55, 'UNQ-0055', 'Slim Straight Jeans',                     'Bottoms',  'EZY Jeans',         59.90, 'UNIQUE'),
(56, 'UNQ-0056', 'Slim Straight Jeans Selvedge',            'Bottoms',  'EZY Jeans',         59.90, 'UNIQUE'),
(57, 'UNQ-0057', 'Selvedge Straight Jeans',                 'Bottoms',  'EZY Jeans',         59.90, 'UNIQUE'),
(58, 'UNQ-0058', 'EZY Ultra Stretch Jeans',                 'Bottoms',  'EZY Jeans',         59.90, 'UNIQUE'),
(59, 'UNQ-0059', 'EZY Wide Straight Jeans',                 'Bottoms',  'EZY Jeans',         49.90, 'UNIQUE'),
(60, 'UNQ-0060', 'Wide Tapered Jeans',                      'Bottoms',  'EZY Jeans',         59.90, 'UNIQUE'),
(61, 'UNQ-0061', 'Smart Ankle Pants',                       'Bottoms',  'Smart Ankle',       49.90, 'UNIQUE'),
(62, 'UNQ-0062', 'Smart Ankle Pants Women',                 'Bottoms',  'Smart Ankle',       39.90, 'UNIQUE'),
(63, 'UNQ-0063', 'Smart Ankle Pants Pinstripe',             'Bottoms',  'Smart Ankle',       39.90, 'UNIQUE'),
(64, 'UNQ-0064', 'Smart Ankle Pants Pattern',               'Bottoms',  'Smart Ankle',       49.90, 'UNIQUE'),
(65, 'UNQ-0065', 'Smart Wide Pants Striped',                'Bottoms',  'Smart Ankle',       49.90, 'UNIQUE'),
(66, 'UNQ-0066', 'Stretch Easy Ankle Pants Denim',          'Bottoms',  'Ultra Stretch',     49.90, 'UNIQUE'),
(67, 'UNQ-0067', 'Stretch Easy Shorts Denim',               'Bottoms',  'Ultra Stretch',     39.90, 'UNIQUE'),
(68, 'UNQ-0068', 'Cotton Relaxed Ankle Pants Denim',        'Bottoms',  'Ultra Stretch',     39.90, 'UNIQUE'),
(69, 'UNQ-0069', 'Denim Half Pants',                        'Bottoms',  'Ultra Stretch',     39.90, 'UNIQUE'),
(70, 'UNQ-0070', 'Denim Shorts 3.5 Inch',                   'Bottoms',  'Ultra Stretch',     39.90, 'UNIQUE'),
(71, 'UNQ-0071', 'Cotton Easy Shorts Denim',                'Bottoms',  'Ultra Stretch',     29.90, 'UNIQUE'),
(72, 'UNQ-0072', 'Denim Boxy Shirt Half Sleeve',            'Bottoms',  'Ultra Stretch',     39.90, 'UNIQUE'),
(73, 'UNQ-0073', 'Denim Shirt',                             'Bottoms',  'Ultra Stretch',     49.90, 'UNIQUE'),
(74, 'UNQ-0074', 'Straight Jeans Tall',                     'Bottoms',  'EZY Jeans',         59.90, 'UNIQUE'),
(75, 'UNQ-0075', 'Smart Ankle Pants Tall',                  'Bottoms',  'Smart Ankle',       39.90, 'UNIQUE'),

-- ===== INNERWEAR (15 products) =====
(76, 'UNQ-0076', 'HEATTECH T-Shirt',                        'Innerwear','HEATTECH',          19.90, 'UNIQUE'),
(77, 'UNQ-0077', 'HEATTECH Extra Warm Cashmere Blend T-Shirt','Innerwear','HEATTECH',        29.90, 'UNIQUE'),
(78, 'UNQ-0078', 'HEATTECH Extra Warm Cashmere Blend Turtleneck','Innerwear','HEATTECH',     29.90, 'UNIQUE'),
(79, 'UNQ-0079', 'HEATTECH Ultra Warm T-Shirt',             'Innerwear','HEATTECH',          34.90, 'UNIQUE'),
(80, 'UNQ-0080', 'HEATTECH Ultra Warm High Neck T-Shirt',   'Innerwear','HEATTECH',          34.90, 'UNIQUE'),
(81, 'UNQ-0081', 'HEATTECH Leggings',                       'Innerwear','HEATTECH',          19.90, 'UNIQUE'),
(82, 'UNQ-0082', 'HEATTECH Ultra Warm Leggings',            'Innerwear','HEATTECH',          34.90, 'UNIQUE'),
(83, 'UNQ-0083', 'HEATTECH Tights',                         'Innerwear','HEATTECH',          19.90, 'UNIQUE'),
(84, 'UNQ-0084', 'HEATTECH Ultra Warm Tights',              'Innerwear','HEATTECH',          34.90, 'UNIQUE'),
(85, 'UNQ-0085', 'HEATTECH T-Shirt Scoop Neck',             'Innerwear','HEATTECH',          19.90, 'UNIQUE'),
(86, 'UNQ-0086', 'AIRism Boxer Briefs',                     'Innerwear','AIRism',            14.90, 'UNIQUE'),
(87, 'UNQ-0087', 'AIRism Ultra Seamless Boxer Briefs',      'Innerwear','AIRism',            14.90, 'UNIQUE'),
(88, 'UNQ-0088', 'AIRism T-Shirt V-Neck',                   'Innerwear','AIRism',            14.90, 'UNIQUE'),
(89, 'UNQ-0089', 'AIRism Seamless Hiphuggers',              'Innerwear','AIRism',             9.90, 'UNIQUE'),
(90, 'UNQ-0090', 'AIRism Seamless Hiphuggers High Rise',    'Innerwear','AIRism',             9.90, 'UNIQUE'),

-- ===== ACCESSORIES (10 products) =====
(91,  'UNQ-0091', 'AIRism Bra Camisole',                    'Accessories','AIRism',           29.90, 'UNIQUE'),
(92,  'UNQ-0092', 'AIRism Bra Top',                         'Accessories','AIRism',           29.90, 'UNIQUE'),
(93,  'UNQ-0093', 'AIRism Camisole',                        'Accessories','AIRism',           14.90, 'UNIQUE'),
(94,  'UNQ-0094', 'AIRism Sleeveless Top',                  'Accessories','AIRism',           14.90, 'UNIQUE'),
(95,  'UNQ-0095', 'AIRism Cotton T-Shirt Sleeveless',       'Accessories','AIRism',           19.90, 'UNIQUE'),
(96,  'UNQ-0096', 'DRY Color Ribbed Tank Top',              'Accessories','DRY-EX',            9.90, 'UNIQUE'),
(97,  'UNQ-0097', 'Tank Top',                               'Accessories','Essentials',       19.90, 'UNIQUE'),
(98,  'UNQ-0098', 'HEATTECH Knitted Tights',                'Accessories','HEATTECH',         19.90, 'UNIQUE'),
(99,  'UNQ-0099', 'HEATTECH Leg Shaper Tights',             'Accessories','HEATTECH',         19.90, 'UNIQUE'),
(100, 'UNQ-0100', 'Washable Milano Ribbed Knitted T-Shirt', 'Accessories','Essentials',       39.90, 'UNIQUE');

-- Fact table for transactions
CREATE OR REPLACE TABLE DEMO_DB.UNQUE.FACT_TRANSACTIONS (
    TXN_ID          INT,
    CUSTOMER_ID     INT,
    PRODUCT_ID      INT,
    STORE_ID        INT,
    TXN_DATE        DATE,
    QTY             INT,
    UNIT_PRICE      DECIMAL(10,2),
    TOTAL_AMOUNT    DECIMAL(10,2),
    CHANNEL         VARCHAR(20),
    PAYMENT_METHOD  VARCHAR(20)
);

-- Insert 1M synthetic transactions joined to dimension tables
INSERT INTO DEMO_DB.UNQUE.FACT_TRANSACTIONS
WITH channels AS (
    SELECT column1 AS id, column2 AS channel FROM (VALUES
        (1,'retail'),(2,'online'),(3,'mobile')
    )
),
payments AS (
    SELECT column1 AS id, column2 AS method FROM (VALUES
        (1,'credit'),(2,'debit'),(3,'cash'),(4,'digital_wallet')
    )
),
raw_txn AS (
    SELECT
        ROW_NUMBER() OVER (ORDER BY SEQ4())              AS txn_id,
        UNIFORM(1, 10000, RANDOM())                      AS customer_id,
        UNIFORM(1, 100,   RANDOM())                      AS product_id,
        UNIFORM(1, 10,    RANDOM())                      AS store_id,
        DATEADD('day', -UNIFORM(0, 730, RANDOM()), CURRENT_DATE()) AS txn_date,
        UNIFORM(1, 5, RANDOM())                          AS qty,
        UNIFORM(1, 3, RANDOM())                          AS chan_id,
        UNIFORM(1, 4, RANDOM())                          AS pay_id
    FROM TABLE(GENERATOR(ROWCOUNT => 1000000))
)
SELECT
    r.txn_id,
    r.customer_id,
    r.product_id,
    r.store_id,
    r.txn_date,
    r.qty,
    p.UNIT_PRICE,
    ROUND(r.qty * p.UNIT_PRICE, 2) AS total_amount,
    c.channel,
    pm.method
FROM raw_txn r
JOIN DEMO_DB.UNQUE.DIM_PRODUCTS p ON r.product_id = p.PRODUCT_ID
JOIN channels c  ON r.chan_id = c.id
JOIN payments pm ON r.pay_id = pm.id;

-- =============================================================
-- SQL Views for Streamlit Dashboard
-- =============================================================

-- V_SALES_BY_REGION: Revenue rollup by region with time trends and channel breakdown
CREATE OR REPLACE VIEW DEMO_DB.UNQUE.V_SALES_BY_REGION AS
SELECT
    CASE
        WHEN s.COUNTRY_CODE IN ('US','CA','BR','MX') THEN 'Americas'
        WHEN s.COUNTRY_CODE IN ('FR','ZA')           THEN 'EMEA'
        WHEN s.COUNTRY_CODE IN ('JP','AU')           THEN 'APAC'
    END                                              AS REGION,
    s.CITY_NAME,
    s.COUNTRY_CODE,
    f.CHANNEL,
    DATE_TRUNC('month', f.TXN_DATE)                  AS TXN_MONTH,
    DATE_TRUNC('week', f.TXN_DATE)                   AS TXN_WEEK,
    f.TXN_DATE,
    COUNT(*)                                         AS NUM_TRANSACTIONS,
    SUM(f.QTY)                                       AS TOTAL_UNITS,
    SUM(f.TOTAL_AMOUNT)                              AS TOTAL_REVENUE,
    AVG(f.TOTAL_AMOUNT)                              AS AVG_ORDER_VALUE
FROM DEMO_DB.UNQUE.FACT_TRANSACTIONS f
JOIN DEMO_DB.UNQUE.DIM_STORES s ON f.STORE_ID = s.STORE_ID
GROUP BY 1,2,3,4,5,6,7;

-- V_CHANNEL_MIX: Retail vs online vs mobile breakdown by region over time
CREATE OR REPLACE VIEW DEMO_DB.UNQUE.V_CHANNEL_MIX AS
SELECT
    CASE
        WHEN s.COUNTRY_CODE IN ('US','CA','BR','MX') THEN 'Americas'
        WHEN s.COUNTRY_CODE IN ('FR','ZA')           THEN 'EMEA'
        WHEN s.COUNTRY_CODE IN ('JP','AU')           THEN 'APAC'
    END                                              AS REGION,
    f.CHANNEL,
    DATE_TRUNC('month', f.TXN_DATE)                  AS TXN_MONTH,
    COUNT(*)                                         AS NUM_TRANSACTIONS,
    SUM(f.TOTAL_AMOUNT)                              AS TOTAL_REVENUE,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (
        PARTITION BY
            CASE
                WHEN s.COUNTRY_CODE IN ('US','CA','BR','MX') THEN 'Americas'
                WHEN s.COUNTRY_CODE IN ('FR','ZA')           THEN 'EMEA'
                WHEN s.COUNTRY_CODE IN ('JP','AU')           THEN 'APAC'
            END,
            DATE_TRUNC('month', f.TXN_DATE)
    ), 2)                                            AS PCT_OF_TRANSACTIONS,
    ROUND(SUM(f.TOTAL_AMOUNT) * 100.0 / SUM(SUM(f.TOTAL_AMOUNT)) OVER (
        PARTITION BY
            CASE
                WHEN s.COUNTRY_CODE IN ('US','CA','BR','MX') THEN 'Americas'
                WHEN s.COUNTRY_CODE IN ('FR','ZA')           THEN 'EMEA'
                WHEN s.COUNTRY_CODE IN ('JP','AU')           THEN 'APAC'
            END,
            DATE_TRUNC('month', f.TXN_DATE)
    ), 2)                                            AS PCT_OF_REVENUE
FROM DEMO_DB.UNQUE.FACT_TRANSACTIONS f
JOIN DEMO_DB.UNQUE.DIM_STORES s ON f.STORE_ID = s.STORE_ID
GROUP BY 1,2,3;

-- V_PRODUCT_PERFORMANCE: Top products by revenue/units with category rollups
CREATE OR REPLACE VIEW DEMO_DB.UNQUE.V_PRODUCT_PERFORMANCE AS
SELECT
    p.PRODUCT_ID,
    p.SKU,
    p.PRODUCT_NAME,
    p.CATEGORY,
    p.SUBCATEGORY,
    p.UNIT_PRICE                                     AS LIST_PRICE,
    DATE_TRUNC('month', f.TXN_DATE)                  AS TXN_MONTH,
    COUNT(*)                                         AS NUM_TRANSACTIONS,
    SUM(f.QTY)                                       AS TOTAL_UNITS_SOLD,
    SUM(f.TOTAL_AMOUNT)                              AS TOTAL_REVENUE,
    AVG(f.TOTAL_AMOUNT)                              AS AVG_ORDER_VALUE,
    COUNT(DISTINCT f.CUSTOMER_ID)                    AS UNIQUE_BUYERS
FROM DEMO_DB.UNQUE.FACT_TRANSACTIONS f
JOIN DEMO_DB.UNQUE.DIM_PRODUCTS p ON f.PRODUCT_ID = p.PRODUCT_ID
GROUP BY 1,2,3,4,5,6,7;

CREATE STAGE IF NOT EXISTS UNQUE_STAGE;

CREATE OR REPLACE STREAMLIT DEMO_DB.UNQUE.UNIQUE_CDP_DEMO
    FROM @DEMO_DB.UNQUE.UNQUE_STAGE
    MAIN_FILE = 'streamlit_app.py'
    QUERY_WAREHOUSE = UNQUE_TRANSFORM_WH
    COMMENT = 'UNIQUE DEMO CDP via Streamlit + Marketplace Enrichment';
