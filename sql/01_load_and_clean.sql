-- =============================================================================
-- 01_load_and_clean.sql
-- MySQL 8.0+ | Raw ELT Staging, Data Filtering, Quarantine & Clean Star Schema
-- Project: RetailPulse E-Commerce Sales, Discount & Profit Growth Analyzer
-- =============================================================================

CREATE DATABASE IF NOT EXISTS retailpulse_sales
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE retailpulse_sales;

DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dq_quarantine_orders;
DROP TABLE IF EXISTS dq_cleaning_log;
DROP TABLE IF EXISTS raw_orders_2025;
DROP TABLE IF EXISTS raw_customers;
DROP TABLE IF EXISTS raw_products;

-- -----------------------------------------------------------------------------
-- 1. RAW STAGING TABLES (Load as VARCHAR so dirty formats never break load)
-- -----------------------------------------------------------------------------
CREATE TABLE raw_products (
    product_id   VARCHAR(40),
    product_name VARCHAR(150),
    category     VARCHAR(80),
    sub_category VARCHAR(80),
    unit_price   VARCHAR(40),
    unit_cost    VARCHAR(40)
);

CREATE TABLE raw_customers (
    customer_id   VARCHAR(40),
    customer_name VARCHAR(120),
    email         VARCHAR(150),
    region        VARCHAR(60),
    segment       VARCHAR(60)
);

CREATE TABLE raw_orders_2025 (
    order_id      VARCHAR(40),
    order_date    VARCHAR(40),
    order_month   VARCHAR(20),
    customer_id   VARCHAR(40),
    product_id    VARCHAR(40),
    category      VARCHAR(80),
    region        VARCHAR(60),
    segment       VARCHAR(60),
    payment_mode  VARCHAR(40),
    quantity      VARCHAR(20),
    unit_price    VARCHAR(40),
    discount_pct  VARCHAR(20),
    shipping_cost VARCHAR(30),
    order_status  VARCHAR(40)
);

-- Load CSVs from data/raw/
LOAD DATA LOCAL INFILE 'data/raw/raw_products.csv'
INTO TABLE raw_products FIELDS TERMINATED BY ',' ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'data/raw/raw_customers.csv'
INTO TABLE raw_customers FIELDS TERMINATED BY ',' ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'data/raw/raw_orders_2025.csv'
INTO TABLE raw_orders_2025 FIELDS TERMINATED BY ',' ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 ROWS;

-- -----------------------------------------------------------------------------
-- 2. CLEAN DIMENSIONS (Filter QA rows, Deduplicate & Standardize)
-- -----------------------------------------------------------------------------
CREATE TABLE dim_product (
    product_id   VARCHAR(30) PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    category     VARCHAR(60) NOT NULL,
    sub_category VARCHAR(60) NOT NULL,
    unit_price   DECIMAL(10,2) NOT NULL,
    unit_cost    DECIMAL(10,2) NOT NULL
);

INSERT INTO dim_product
WITH dedup_p AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY TRIM(product_id) ORDER BY product_name) AS rn
    FROM raw_products
    WHERE UPPER(TRIM(product_id)) NOT LIKE '%TEST%'
)
SELECT
    TRIM(product_id),
    TRIM(product_name),
    CASE LOWER(TRIM(category))
        WHEN 'electronics' THEN 'Electronics'
        WHEN 'elec'        THEN 'Electronics'
        WHEN 'apparel'     THEN 'Apparel'
        WHEN 'apparel_fashion' THEN 'Apparel'
        WHEN 'home & furniture'   THEN 'Home & Furniture'
        WHEN 'home and furniture' THEN 'Home & Furniture'
        WHEN 'home_furn'          THEN 'Home & Furniture'
        WHEN 'beauty & personal care' THEN 'Beauty & Personal Care'
        WHEN 'beauty'                 THEN 'Beauty & Personal Care'
        WHEN 'beauty_care'            THEN 'Beauty & Personal Care'
        ELSE 'Appliances'
    END,
    TRIM(sub_category),
    CAST(REGEXP_REPLACE(TRIM(unit_price), '[^0-9.-]', '') AS DECIMAL(10,2)),
    CAST(REGEXP_REPLACE(TRIM(unit_cost), '[^0-9.-]', '') AS DECIMAL(10,2))
FROM dedup_p
WHERE rn = 1;

CREATE TABLE dim_customer (
    customer_id   VARCHAR(30) PRIMARY KEY,
    customer_name VARCHAR(120) NOT NULL,
    email         VARCHAR(150) NOT NULL,
    region        VARCHAR(30) NOT NULL,
    segment       VARCHAR(40) NOT NULL
);

INSERT INTO dim_customer
WITH dedup_c AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY TRIM(customer_id) ORDER BY email) AS rn
    FROM raw_customers
    WHERE TRIM(customer_id) NOT LIKE 'QA-%'
      AND LOWER(TRIM(email)) NOT LIKE '%@retailpulse.internal'
)
SELECT
    TRIM(customer_id),
    TRIM(customer_name),
    LOWER(TRIM(email)),
    CASE LOWER(TRIM(region))
        WHEN 'west'       THEN 'West'
        WHEN 'west_zone'  THEN 'West'
        WHEN 'south'      THEN 'South'
        WHEN 'north'      THEN 'North'
        WHEN 'north_zone' THEN 'North'
        ELSE 'East'
    END,
    TRIM(segment)
FROM dedup_c
WHERE rn = 1;

-- -----------------------------------------------------------------------------
-- 3. QUARANTINE LOG & CLEAN FACT_ORDERS
-- -----------------------------------------------------------------------------
CREATE TABLE dq_quarantine_orders (
    order_id      VARCHAR(40),
    customer_id   VARCHAR(40),
    order_month   VARCHAR(20),
    order_status  VARCHAR(40),
    filter_reason VARCHAR(120)
);

INSERT INTO dq_quarantine_orders
WITH dedup_o AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY TRIM(order_id) ORDER BY order_date) AS rn
    FROM raw_orders_2025
)
SELECT
    TRIM(order_id),
    TRIM(customer_id),
    TRIM(order_month),
    TRIM(order_status),
    CASE
        WHEN TRIM(order_id) LIKE 'ORD-QA-%' OR TRIM(product_id) NOT IN (SELECT product_id FROM dim_product) THEN 'Internal QA / Test Order'
        WHEN TRIM(customer_id) NOT IN (SELECT customer_id FROM dim_customer) THEN 'Orphan / Missing Customer ID'
        WHEN TRIM(order_status) IN ('Cancelled', 'Payment Failed') THEN 'Cancelled or Payment Failed Order'
        ELSE 'Negative Quantity or Zero Price Glitch'
    END
FROM dedup_o
WHERE rn = 1
  AND (
      TRIM(order_id) LIKE 'ORD-QA-%'
      OR TRIM(product_id) NOT IN (SELECT product_id FROM dim_product)
      OR TRIM(customer_id) NOT IN (SELECT customer_id FROM dim_customer)
      OR TRIM(order_status) IN ('Cancelled', 'Payment Failed')
      OR CAST(TRIM(quantity) AS SIGNED) <= 0
      OR CAST(REGEXP_REPLACE(TRIM(unit_price), '[^0-9.-]', '') AS DECIMAL(10,2)) <= 0
  );

CREATE TABLE fact_orders (
    order_id        VARCHAR(30) PRIMARY KEY,
    order_date      DATE NOT NULL,
    order_month     CHAR(7) NOT NULL,
    customer_id     VARCHAR(30) NOT NULL,
    product_id      VARCHAR(30) NOT NULL,
    product_name    VARCHAR(150) NOT NULL,
    category        VARCHAR(60) NOT NULL,
    region          VARCHAR(30) NOT NULL,
    segment         VARCHAR(40) NOT NULL,
    payment_mode    VARCHAR(30) NOT NULL,
    order_status    VARCHAR(20) NOT NULL,
    is_returned     TINYINT NOT NULL,
    quantity        INT NOT NULL,
    unit_price      DECIMAL(10,2) NOT NULL,
    unit_cost       DECIMAL(10,2) NOT NULL,
    discount_pct    DECIMAL(5,1) NOT NULL,
    discount_band   VARCHAR(30) NOT NULL,
    gross_sales     DECIMAL(12,2) NOT NULL,
    discount_amount DECIMAL(12,2) NOT NULL,
    net_sales       DECIMAL(12,2) NOT NULL,
    cogs            DECIMAL(12,2) NOT NULL,
    shipping_cost   DECIMAL(10,2) NOT NULL,
    net_profit      DECIMAL(12,2) NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id),
    FOREIGN KEY (product_id)  REFERENCES dim_product(product_id)
);

INSERT INTO fact_orders
WITH dedup_o AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY TRIM(order_id) ORDER BY order_date) AS rn
    FROM raw_orders_2025
),
parsed AS (
    SELECT
        TRIM(o.order_id) AS order_id,
        COALESCE(
            STR_TO_DATE(TRIM(o.order_date), '%Y-%m-%d'),
            STR_TO_DATE(TRIM(o.order_date), '%m/%d/%Y'),
            STR_TO_DATE(TRIM(o.order_date), '%d-%b-%Y'),
            STR_TO_DATE(TRIM(o.order_date), '%Y/%m/%d')
        ) AS order_dt,
        TRIM(o.customer_id) AS customer_id,
        p.product_id,
        p.product_name,
        p.category,
        c.region,
        c.segment,
        TRIM(o.payment_mode) AS payment_mode,
        TRIM(o.order_status) AS order_status,
        IF(TRIM(o.order_status) = 'Returned', 1, 0) AS is_returned,
        CAST(TRIM(o.quantity) AS UNSIGNED) AS quantity,
        CAST(REGEXP_REPLACE(TRIM(o.unit_price), '[^0-9.-]', '') AS DECIMAL(10,2)) AS unit_price,
        p.unit_cost,
        CAST(TRIM(o.discount_pct) AS DECIMAL(5,1)) AS discount_pct,
        CAST(TRIM(o.shipping_cost) AS DECIMAL(10,2)) AS shipping_cost
    FROM dedup_o o
    JOIN dim_customer c ON TRIM(o.customer_id) = c.customer_id
    JOIN dim_product  p ON TRIM(o.product_id)  = p.product_id
    WHERE o.rn = 1
      AND TRIM(o.order_id) NOT LIKE 'ORD-QA-%'
      AND TRIM(o.order_status) IN ('Delivered', 'Returned')
      AND CAST(TRIM(o.quantity) AS SIGNED) > 0
      AND CAST(REGEXP_REPLACE(TRIM(o.unit_price), '[^0-9.-]', '') AS DECIMAL(10,2)) > 0
)
SELECT
    order_id,
    order_dt,
    DATE_FORMAT(order_dt, '%Y-%m') AS order_month,
    customer_id, product_id, product_name, category, region, segment, payment_mode,
    order_status, is_returned, quantity, unit_price, unit_cost, discount_pct,
    CASE
        WHEN discount_pct = 0    THEN '0% (Full Price)'
        WHEN discount_pct <= 10  THEN '1-10% (Light)'
        WHEN discount_pct <= 20  THEN '11-20% (Moderate)'
        WHEN discount_pct <= 30  THEN '21-30% (Heavy)'
        ELSE '31%+ (Over-Discounted)'
    END AS discount_band,
    ROUND(quantity * unit_price, 2) AS gross_sales,
    IF(is_returned = 0, ROUND(quantity * unit_price * (discount_pct / 100), 2), 0.00) AS discount_amount,
    IF(is_returned = 0, ROUND(quantity * unit_price * (1 - discount_pct / 100), 2), 0.00) AS net_sales,
    IF(is_returned = 0, ROUND(quantity * unit_cost, 2), 0.00) AS cogs,
    shipping_cost,
    ROUND(
        IF(is_returned = 0, ROUND(quantity * unit_price * (1 - discount_pct / 100), 2) - ROUND(quantity * unit_cost, 2), 0.00)
        - shipping_cost,
        2
    ) AS net_profit
FROM parsed;

CREATE TABLE dq_cleaning_log (
    source_table     VARCHAR(60) PRIMARY KEY,
    raw_rows         INT NOT NULL,
    clean_rows       INT NOT NULL,
    filtered_out     INT NOT NULL,
    cleaning_summary VARCHAR(300) NOT NULL
);

INSERT INTO dq_cleaning_log
SELECT 'raw_products', (SELECT COUNT(*) FROM raw_products), (SELECT COUNT(*) FROM dim_product),
       (SELECT COUNT(*) FROM raw_products) - (SELECT COUNT(*) FROM dim_product),
       'Removed test SKUs & duplicate SKUs; standardized categories & currency'
UNION ALL
SELECT 'raw_customers', (SELECT COUNT(*) FROM raw_customers), (SELECT COUNT(*) FROM dim_customer),
       (SELECT COUNT(*) FROM raw_customers) - (SELECT COUNT(*) FROM dim_customer),
       'Removed internal QA accounts & duplicate customer records; normalized regions'
UNION ALL
SELECT 'raw_orders_2025', (SELECT COUNT(*) FROM raw_orders_2025), (SELECT COUNT(*) FROM fact_orders),
       (SELECT COUNT(*) FROM raw_orders_2025) - (SELECT COUNT(*) FROM fact_orders),
       'Filtered duplicate, cancelled/failed, QA test, negative-qty/zero-price & orphan orders';
