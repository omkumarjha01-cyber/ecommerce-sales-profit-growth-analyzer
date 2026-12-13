-- =============================================================================
-- 02_growth_and_profit_queries.sql
-- MySQL 8.0+ | 6 Business Growth & Profit Diagnostic Queries
-- Project: RetailPulse E-Commerce Sales, Discount & Profit Growth Analyzer
-- =============================================================================

USE retailpulse_sales;

-- =============================================================================
-- Q1. 12-Month Net Sales, Net Profit, Margin % & Return Rate Trend
-- =============================================================================
SELECT
    order_month,
    COUNT(*)                                                AS total_orders,
    SUM(is_returned)                                        AS returned_orders,
    ROUND(AVG(is_returned) * 100, 2)                        AS return_rate_pct,
    ROUND(SUM(net_sales), 2)                                AS net_sales,
    ROUND(SUM(net_profit), 2)                               AS net_profit,
    ROUND(SUM(net_profit) / NULLIF(SUM(net_sales), 0) * 100, 2) AS profit_margin_pct
FROM fact_orders
GROUP BY order_month
ORDER BY order_month;


-- =============================================================================
-- Q2. Category Profitability & Return Leakage Ranking
-- =============================================================================
SELECT
    category,
    COUNT(*)                                                AS orders,
    ROUND(AVG(discount_pct), 1)                             AS avg_discount_pct,
    ROUND(AVG(is_returned) * 100, 2)                        AS return_rate_pct,
    ROUND(SUM(net_sales), 2)                                AS net_sales,
    ROUND(SUM(discount_amount), 2)                          AS total_discounts,
    ROUND(SUM(CASE WHEN is_returned = 1 THEN shipping_cost ELSE 0 END), 2) AS return_cost_leakage,
    ROUND(SUM(net_profit), 2)                               AS net_profit,
    ROUND(SUM(net_profit) / NULLIF(SUM(net_sales), 0) * 100, 2) AS profit_margin_pct
FROM fact_orders
GROUP BY category
ORDER BY net_profit DESC;


-- =============================================================================
-- Q3. Regional Performance & Return Rate Comparison
-- =============================================================================
SELECT
    region,
    COUNT(*)                                                AS orders,
    ROUND(AVG(is_returned) * 100, 2)                        AS return_rate_pct,
    ROUND(SUM(net_sales), 2)                                AS net_sales,
    ROUND(SUM(net_profit), 2)                               AS net_profit,
    ROUND(SUM(net_profit) / NULLIF(SUM(net_sales), 0) * 100, 2) AS profit_margin_pct
FROM fact_orders
GROUP BY region
ORDER BY net_profit DESC;


-- =============================================================================
-- Q4. The Discount Trap: Margin Collapse Across Discount Bands
-- =============================================================================
SELECT
    discount_band,
    COUNT(*)                                                AS orders,
    ROUND(COUNT(*) / SUM(COUNT(*)) OVER () * 100, 1)        AS order_share_pct,
    ROUND(SUM(net_sales), 2)                                AS net_sales,
    ROUND(SUM(net_profit), 2)                               AS net_profit,
    ROUND(SUM(net_profit) / NULLIF(SUM(net_sales), 0) * 100, 2) AS profit_margin_pct
FROM fact_orders
GROUP BY discount_band
ORDER BY profit_margin_pct DESC;


-- =============================================================================
-- Q5. COD vs. Prepaid Return Rate & Reverse-Logistics Cost Leakage
-- =============================================================================
SELECT
    payment_mode,
    COUNT(*)                                                AS orders,
    SUM(is_returned)                                        AS returned_orders,
    ROUND(AVG(is_returned) * 100, 2)                        AS return_rate_pct,
    ROUND(SUM(CASE WHEN is_returned = 1 THEN shipping_cost ELSE 0 END), 2) AS return_shipping_loss,
    ROUND(SUM(net_profit), 2)                               AS net_profit
FROM fact_orders
GROUP BY payment_mode
ORDER BY return_rate_pct DESC;


-- =============================================================================
-- Q6. Pareto 80/20 VIP Customer Analysis (Top 20% Profit Contribution)
-- =============================================================================
WITH cust_profit AS (
    SELECT
        customer_id,
        COUNT(*) AS orders,
        ROUND(SUM(net_sales), 2)  AS net_sales,
        ROUND(SUM(net_profit), 2) AS net_profit,
        NTILE(5) OVER (ORDER BY SUM(net_profit) DESC) AS profit_quintile
    FROM fact_orders
    GROUP BY customer_id
)
SELECT
    IF(profit_quintile = 1, 'Top 20% VIP Customers', 'Remaining 80% Customers') AS customer_tier,
    COUNT(*)                                                AS customers,
    SUM(orders)                                             AS total_orders,
    ROUND(SUM(net_profit), 2)                               AS net_profit,
    ROUND(SUM(net_profit) / SUM(SUM(net_profit)) OVER () * 100, 1) AS profit_share_pct
FROM cust_profit
GROUP BY customer_tier
ORDER BY net_profit DESC;
