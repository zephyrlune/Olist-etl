from sqlalchemy import text
from db import get_engine

engine = get_engine()

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT version();")
        )

        print(result.scalar())
        print("Database connection successful!")

finally:
    engine.dispose()