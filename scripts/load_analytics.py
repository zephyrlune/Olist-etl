from pathlib import Path

from db import get_engine
from sqlalchemy import text

engine = get_engine()

PROJECT_DIR = Path(__file__).resolve().parent.parent
SQL_DIR = PROJECT_DIR / "sql"

SQL_FILES = [
    "01_create_analytics_schema.sql",
    "02_create_dimensions.sql",
    "04_create_fact_tables.sql",
    "07_truncate_analytics_tables.sql",
    "03_load_dimensions.sql",
    "05_load_fact_tables.sql",
    "06_data_validation.sql"
]

def load_analytics():

    try:
        with engine.begin() as connection:

            for filename in SQL_FILES:

                file_path = SQL_DIR / filename

                if not file_path.exists():
                    raise FileNotFoundError(
                        f"SQL file not found: {file_path}"
                    )

                sql_script = file_path.read_text(
                    encoding="utf-8"
                )

                print(f"Executing {filename}...")

                connection.execute(text(sql_script))

                print(f"Completed {filename}")

        print("\nAnalytics ETL completed successfully!")

    except Exception as e:
        print(f"\nAnalytics ETL failed: {e}")
        raise


if __name__ == "__main__":
    load_analytics()
