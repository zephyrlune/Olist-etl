import pandas as pd
from db import get_engine
from sqlalchemy import text

engine = get_engine()

def load_data(cleaned_data: dict):

    if not isinstance(cleaned_data, dict):
        raise TypeError("cleaned_data must be a dictionary")

    with engine.begin() as connection:

        connection.execute(
            text("CREATE SCHEMA IF NOT EXISTS staging")
        )

        for table_name, df in cleaned_data.items():

            if not isinstance(df, pd.DataFrame):
                raise TypeError(
                    f"{table_name} must be a DataFrame"
                )

            if df.empty:
                print(f"Skipping {table_name}: empty DataFrame")
                continue

            df.to_sql(
                name=table_name,
                con=connection,
                schema="staging",
                if_exists="replace",
                index=False,
                chunksize=1000,
                method="multi"
            )

            print(
                f"Loaded {len(df)} rows into staging.{table_name}"
            )

    print("Staging load completed successfully!")


def close_connection():
    engine.dispose()
