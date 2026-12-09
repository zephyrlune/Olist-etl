
from db import get_engine
from transform import transform_data


def load_data():
    #extract and transform the source data
    data = transform_data()

    engine = get_engine()

    try:
        with engine.begin() as connection:

            #create schemas if they do not exist
            from sqlalchemy import text

            connection.execute(text(
                "CREATE SCHEMA IF NOT EXISTS staging"
            ))
            connection.execute(text(
                "CREATE SCHEMA IF NOT EXISTS analytics"
            ))

            # Load each DataFrame into PostgreSQL
            for table_name, df in data.items():

                df.to_sql(
                    name=table_name,
                    con=connection,
                    schema="staging",
                    if_exists="replace",
                    index=False,
                    chunksize=2000,
                    method="multi",
                )

                print(
                    f"Loaded staging.{table_name}: "
                    f"{len(df)} rows"
                )

            # Execute analytics SQL
            with open(
                "sql/analytics.sql",
                "r",
                encoding="utf-8"
            ) as file:
                sql_script = file.read()

            # Execute each SQL statement
            statements = [
                statement.strip()
                for statement in sql_script.split(";")
                if statement.strip()
            ]

            for statement in statements:
                connection.execute(text(statement))

        print("ETL pipeline completed successfully!")

    finally:
        engine.dispose()


if __name__ == "__main__":
    load_data()
