INSERT INTO analytics.fact_order_items (
    order_id,
    order_item_id,
    customer_key,
    product_key,
    purchase_date_key,
    order_status,
    price,
    freight_value
)

SELECT
    oi.order_id,
    oi.order_item_id,

    dc.customer_key,
    dp.product_key,

    TO_CHAR(
        o.order_purchase_timestamp::DATE,
        'YYYYMMDD'
    )::INTEGER AS purchase_date_key,

    o.order_status,

    oi.price,
    oi.freight_value

FROM staging.order_items oi

JOIN staging.orders o
    ON oi.order_id = o.order_id

LEFT JOIN analytics.dim_customers dc
    ON o.customer_id = dc.customer_id

LEFT JOIN analytics.dim_products dp
    ON oi.product_id = dp.product_id

ON CONFLICT (order_id, order_item_id)
DO UPDATE SET
    customer_key = EXCLUDED.customer_key,
    product_key = EXCLUDED.product_key,
    purchase_date_key = EXCLUDED.purchase_date_key,
    order_status = EXCLUDED.order_status,
    price = EXCLUDED.price,
    freight_value = EXCLUDED.freight_value;
