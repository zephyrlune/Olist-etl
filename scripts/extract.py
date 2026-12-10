
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

FILES = {
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "products": "olist_products_dataset.csv",
}

REQUIRED_COLUMNS = {
    "orders": [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
    ],
    "customers": [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state",
    ],
    "order_items": [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "shipping_limit_date",
        "price",
        "freight_value",
    ],
    "products": [
        "product_id",
        "product_category_name",
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ],
}


def extract_data():
    data = {}

    for table_name, filename in FILES.items():
        file_path = DATA_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        df = pd.read_csv(file_path)

        #standardize column names, no whitespace all lowercase
        df.columns = df.columns.str.strip().str.lower()

        #check if theres missing columns
        missing_columns = set(REQUIRED_COLUMNS[table_name]) - set(df.columns)

        if missing_columns:
            raise ValueError(
                f"{table_name} is missing columns: {missing_columns}"
            )

        #remove completely identical rows
        original_count = len(df)
        df = df.drop_duplicates().copy()

        print(
            f"Extracted {table_name}: {len(df)} rows "
            f"({original_count - len(df)} exact duplicates removed)"
        )

        data[table_name] = df

    return data
