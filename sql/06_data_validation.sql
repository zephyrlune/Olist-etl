

-- CHECK DIMENSION ROW COUNTS

SELECT 'dim_customers' AS table_name,
       COUNT(*) AS total_rows
FROM analytics.dim_customers

UNION ALL

SELECT 'dim_products',
       COUNT(*)
FROM analytics.dim_products

UNION ALL

SELECT 'dim_date',
       COUNT(*)
FROM analytics.dim_date;


-- CHECK FACT TABLE ROW COUNT

SELECT
    COUNT(*) AS total_fact_rows
FROM analytics.fact_order_items;


-- COMPARE STAGING AND FACT ROW COUNTS

SELECT
    (SELECT COUNT(*)
     FROM staging.order_items) AS staging_rows,

    (SELECT COUNT(*)
     FROM analytics.fact_order_items) AS fact_rows;


-- CHECK DUPLICATE BUSINESS KEYS

SELECT
    order_id,
    order_item_id,
    COUNT(*) AS duplicate_count
FROM analytics.fact_order_items
GROUP BY
    order_id,
    order_item_id
HAVING COUNT(*) > 1;


-- CHECK MISSING FOREIGN KEYS

SELECT
    COUNT(*) FILTER (
        WHERE customer_key IS NULL
    ) AS missing_customer_keys,

    COUNT(*) FILTER (
        WHERE product_key IS NULL
    ) AS missing_product_keys,

    COUNT(*) FILTER (
        WHERE purchase_date_key IS NULL
    ) AS missing_date_keys

FROM analytics.fact_order_items;


-- CHECK TOTAL SALES

SELECT
    SUM(price) AS total_sales,
    SUM(freight_value) AS total_freight
FROM analytics.fact_order_items;


-- CHECK TOTAL SALES AGAINST STAGING

SELECT
    (SELECT SUM(price)
     FROM staging.order_items) AS staging_sales,

    (SELECT SUM(price)
     FROM analytics.fact_order_items) AS analytics_sales;


-- CHECK FACT TABLE SAMPLE

SELECT *
FROM analytics.fact_order_items
LIMIT 20;
