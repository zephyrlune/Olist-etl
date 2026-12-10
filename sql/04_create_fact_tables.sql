CREATE TABLE IF NOT EXISTS analytics.fact_order_items (

    -- surrogate primary key
    order_item_key SERIAL PRIMARY KEY,

    -- composite business key
    order_id VARCHAR(50) NOT NULL,
    order_item_id INTEGER NOT NULL,

    -- foreign keys
    customer_key INTEGER,
    product_key INTEGER,
    purchase_date_key INTEGER,

    -- order attributes
    order_status VARCHAR(50),

    -- measures
    price NUMERIC(12,2),
    freight_value NUMERIC(12,2),

    -- preserve original composite key
    CONSTRAINT uq_order_item
        UNIQUE (order_id, order_item_id),

    -- dimension relationships
    CONSTRAINT fk_customer
        FOREIGN KEY (customer_key)
        REFERENCES analytics.dim_customers(customer_key),

    CONSTRAINT fk_product
        FOREIGN KEY (product_key)
        REFERENCES analytics.dim_products(product_key),

    CONSTRAINT fk_purchase_date
        FOREIGN KEY (purchase_date_key)
        REFERENCES analytics.dim_date(date_key)
);