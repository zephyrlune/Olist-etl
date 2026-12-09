
import pandas as pd
from extract import extract_data


def clean_text(df):
    # clean text by stripping whitespace and converting empty strings to NaN
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].replace("", pd.NA)

    return df


def check_primary_key(df, table_name, key_columns):
    if isinstance(key_columns, str):
        key_columns = [key_columns]

    #check if primary key columns have duplicates or null values
    if df[key_columns].isna().any().any():
        raise ValueError(f"{table_name}: NULL primary key found")

    if df.duplicated(subset=key_columns).any():
        raise ValueError(f"{table_name}: duplicate primary key found")


def check_foreign_key(child, parent, child_col, parent_col, relationship):
    # check if foreign key values in child table exist in parent table
    unmatched = ~child[child_col].isin(parent[parent_col])

    if unmatched.any():
        raise ValueError(
            f"{relationship}: {unmatched.sum()} unmatched records found"
        )


def transform_data():
    data = extract_data()

    #clean text fields
    orders = clean_text(data["orders"])
    customers = clean_text(data["customers"])
    order_items = clean_text(data["order_items"])
    products = clean_text(data["products"])

    #validate primary keys
    check_primary_key(orders, "orders", ["order_id"])
    check_primary_key(customers, "customers", ["customer_id"])
    check_primary_key(products, "products", ["product_id"])

    check_primary_key(
        order_items,
        "order_items",
        ["order_id", "order_item_id"]
    )

    #convert timestamp columns
    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]

    for col in date_columns:
        orders[col] = pd.to_datetime(orders[col], errors="coerce")

    #validate timestamp columns
    if orders["order_purchase_timestamp"].isna().any():
        raise ValueError("Invalid or missing purchase timestamps found")

    #convert numeric columns
    for col in ["price", "freight_value", "order_item_id"]:
        order_items[col] = pd.to_numeric(order_items[col], errors="coerce")

    if order_items[["price", "freight_value"]].isna().any().any():
        raise ValueError("Invalid price or freight values found")

    if (order_items[["price", "freight_value"]] < 0).any().any():
        raise ValueError("Negative price or freight values found")

    if (order_items["order_item_id"] % 1 != 0).any():
        raise ValueError("Non-integer order_item_id values found")

    order_items["order_item_id"] = (
        order_items["order_item_id"].astype("int64")
    )

    #convert product measurements
    product_columns = [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ]

    for col in product_columns:
        if col in products.columns:
            products[col] = pd.to_numeric(
                products[col], errors="coerce"
            )

            if (products[col].dropna() < 0).any():
                raise ValueError(
                    f"Negative values found in products.{col}"
                )

    #validate foreign keys
    check_foreign_key(
        orders, customers,
        "customer_id", "customer_id",
        "orders -> customers"
    )

    check_foreign_key(
        order_items, orders,
        "order_id", "order_id",
        "order_items -> orders"
    )

    check_foreign_key(
        order_items, products,
        "product_id", "product_id",
        "order_items -> products"
    )

    #derived columns
    orders["order_purchase_date"] = (
        orders["order_purchase_timestamp"].dt.floor("D")
    )

    order_items["item_total"] = (
        order_items["price"] + order_items["freight_value"]
    )

    cleaned_data = {
        "orders": orders,
        "customers": customers,
        "order_items": order_items,
        "products": products,
    }

    print("Transformation and validation completed.")

    return cleaned_data


if __name__ == "__main__":
    transform_data()
