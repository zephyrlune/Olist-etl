from extract import extract_data
from transform import transform_data
from load import load_data
from load_analytics import load_analytics
from db import get_engine

def main():
    engine = get_engine()
    staging_succeeded = False

    try:
        # Staging ETL
        extracted_data = extract_data()
        cleaned_data = transform_data(extracted_data)
        load_data(cleaned_data, engine)
        staging_succeeded = True

    except Exception as e:
        print(f"Staging ETL process failed: {e}")

    # Analytics 
    if staging_succeeded:
        try:
            load_analytics(engine)
        except Exception as e:
            print(f"Analytics ETL process failed: {e}")


    engine.dispose()


if __name__ == "__main__":
    main()