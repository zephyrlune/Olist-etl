CREATE TABLE IF NOT EXISTS analytics.dim_customers (
    customer_key SERIAL PRIMARY KEY,

    customer_id VARCHAR(50) NOT NULL UNIQUE,
    customer_unique_id VARCHAR(50),

    customer_zip_code_prefix VARCHAR(10),
    customer_city VARCHAR(100),
    customer_state VARCHAR(10)
);

CREATE TABLE IF NOT EXISTS analytics.dim_products (
    product_key SERIAL PRIMARY KEY,

    product_id VARCHAR(50) NOT NULL UNIQUE,

    product_category_name VARCHAR(100),

    product_name_length INTEGER,
    product_description_length INTEGER,
    product_photos_qty INTEGER,

    product_weight_g NUMERIC(10,2),
    product_length_cm NUMERIC(10,2),
    product_height_cm NUMERIC(10,2),
    product_width_cm NUMERIC(10,2)
);

CREATE TABLE IF NOT EXISTS analytics.dim_date (
    date_key INTEGER PRIMARY KEY,

    full_date DATE NOT NULL UNIQUE,

    day INTEGER,
    month INTEGER,
    month_name VARCHAR(20),

    quarter INTEGER,
    year INTEGER,

    day_of_week INTEGER,
    day_name VARCHAR(20),

    is_weekend BOOLEAN
);

