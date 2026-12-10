from extract import extract_data
from transform import transform_data
from load import load_data, close_connection
from load_analytics import load_analytics, close_connection_analytics

def main():
    try:
        #extract data
        extracted_data = extract_data()

        #transform data
        cleaned_data = transform_data(extracted_data)

        #load data into the database
        load_data(cleaned_data)

    except Exception as e:
        print(f"Staging ETL process failed: {e}")

    finally:
        close_connection()

    try:
        #load analytics data into the database
        load_analytics()

    except Exception as e:
        print(f"Analytics ETL process failed: {e}") 

    finally:
        close_connection_analytics()


if __name__ == "__main__":
    main()