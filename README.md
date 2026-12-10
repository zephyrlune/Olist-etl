# Olist E-commerce ETL Pipeline

Python and PostgreSQL ETL pipeline for the Olist Brazilian Ecommerce dataset. It extracts raw CSV data, cleans and validates it with Pandas, loads it into a staging schema, and transforms it into an analytics schema suitable for reporting and analysis.

The pipeline is designed to:
- Validate source files and required columns before loading.
- Detect invalid keys, timestamps, numeric values, and relationships.
- Separate raw cleaned data from analytical data.
- Build dimension and fact tables using a star schema.

## Dataset

The project uses the [Olist Brazilian E-commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), which contains information about customers, orders, products, and order items from a Brazilian marketplace.

The current pipeline uses these four CSV files:

| File | Description |
| --- | --- |
| `olist_customers_dataset.csv` | Customer identifiers and location details |
| `olist_orders_dataset.csv` | Order status and timestamp information |
| `olist_order_items_dataset.csv` | Products, prices, freight costs, and item-level order details |
| `olist_products_dataset.csv` | Product category and physical attributes |


## ETL Pipeline

```mermaid
flowchart LR
    A[CSV files in data/] --> B[Extract<br/>Pandas DataFrames]
    B --> C[Transform<br/>Clean and validate]
    C --> D[Load<br/>staging schema]
    D --> E[SQL transformations]
    E --> F[Analytics schema]

    subgraph Extract
        B
    end

    subgraph Transform
        C
    end

    subgraph Load
        D
        E
        F
    end
```

### Extract

`scripts/extract.py` reads the four CSV files into Pandas DataFrames. It:

- Standardizes column names by trimming whitespace and converting them to lowercase.
- Checks that every required column is present.
- Removes exact duplicate rows.
- Raises an error if a source file is missing or its schema is incomplete.

### Transform

`scripts/transform.py` cleans and validates the extracted data:

- Removes leading and trailing whitespace from text fields.
- Converts empty text values to null values.
- Converts order timestamps to datetime values.
- Converts item IDs, prices, freight values, and product measurements to numeric values.
- Checks primary keys for null or duplicate values.
- Checks foreign keys between orders, customers, products, and order items.
- Rejects missing purchase timestamps, invalid prices or freight values, negative measurements, and non-integer item IDs.

The pipeline stops before loading if a validation rule fails.

### Load

`scripts/load.py` creates the `staging` schema with the cleaned DataFrames.

`scripts/load_analytics.py`  executes the SQL scripts in the required order. The analytics load:

1. Creates the `analytics` schema.
2. Creates customer, product, and date dimensions.
3. Creates the order items fact table.
4. Truncates analytics tables before a fresh load.
5. Loads and updates dimension records.
6. Loads fact records and resolves their dimension keys.

## Database Architecture

### Entity-Relationship Diagram

```mermaid
erDiagram
    DIM_CUSTOMERS ||--o{ FACT_ORDER_ITEMS : "customer_key"
    DIM_PRODUCTS ||--o{ FACT_ORDER_ITEMS : "product_key"
    DIM_DATE ||--o{ FACT_ORDER_ITEMS : "purchase_date_key"

    DIM_CUSTOMERS {
        integer customer_key PK
        varchar customer_id UK
        varchar customer_unique_id
        varchar customer_zip_code_prefix
        varchar customer_city
        varchar customer_state
    }

    DIM_PRODUCTS {
        integer product_key PK
        varchar product_id UK
        varchar product_category_name
        integer product_name_length
        integer product_description_length
        integer product_photos_qty
        numeric product_weight_g
        numeric product_length_cm
        numeric product_height_cm
        numeric product_width_cm
    }

    DIM_DATE {
        integer date_key PK
        date full_date UK
        integer day
        integer month
        varchar month_name
        integer quarter
        integer year
        integer day_of_week
        varchar day_name
        boolean is_weekend
    }

    FACT_ORDER_ITEMS {
        integer order_item_key PK
        varchar order_id
        integer order_item_id
        integer customer_key FK
        integer product_key FK
        integer purchase_date_key FK
        varchar order_status
        numeric price
        numeric freight_value
    }
```


### Tables and Relationships

| Table | Type | Purpose |
| --- | --- | --- |
| `analytics.dim_customers` | Dimension | Stores one record per customer and supports customer location analysis. |
| `analytics.dim_products` | Dimension | Stores product category and physical attributes. |
| `analytics.dim_date` | Dimension | Provides calendar attributes for purchase-date analysis. |
| `analytics.fact_order_items` | Fact | Stores one record per order item with price, freight, status, and dimension keys. |

Relationships:

- `dim_customers.customer_key` is referenced by `fact_order_items.customer_key`.
- `dim_products.product_key` is referenced by `fact_order_items.product_key`.
- `dim_date.date_key` is referenced by `fact_order_items.purchase_date_key`.

## Data Quality and Validation

Data quality checks are applied at two stages:

### Python validation

- Required source columns are present.
- Exact duplicate rows are removed during extraction.
- Primary keys contain no null or duplicate values.
- Order timestamps are valid and purchase timestamps are present.
- Prices and freight values are numeric and non-negative.
- Product measurements are numeric and non-negative.
- Order item IDs are integers.
- Every order references a customer.
- Every order item references an order and product.

### SQL validation

`sql/06_data_validation.sql` is a separate validation script. Run it after the ETL process to check:

- Dimension and fact table row counts.
- Alignment between staging and analytics row counts.
- Duplicate fact business keys.
- Missing customer, product, and date foreign keys.
- Total sales and freight values.
- Agreement between staging and analytics sales totals.
- A sample of fact records.

To inspect the validation results, run the queries in a PostgreSQL client such as pgAdmin or with `psql`:

```powershell
psql -h localhost -p 5432 -U postgres -d ecommerce -f sql\06_data_validation.sql
```

The command prints each validation result in the terminal.

## Technologies Used

- Python
- Pandas
- SQLAlchemy
- Psycopg2
- python-dotenv
- PostgreSQL
- SQL

## Project Structure

```text
ecommerce-etl/
├── data/
│   ├── olist_customers_dataset.csv
│   ├── olist_order_items_dataset.csv
│   ├── olist_orders_dataset.csv
│   └── olist_products_dataset.csv
├── scripts/
│   ├── db.py
│   ├── extract.py
│   ├── load.py
│   ├── load_analytics.py
│   ├── main.py
│   ├── test_connection.py
│   └── transform.py
├── sql/
│   ├── 01_create_analytics_schema.sql
│   ├── 02_create_dimensions.sql
│   ├── 03_load_dimensions.sql
│   ├── 04_create_fact_tables.sql
│   ├── 05_load_fact_tables.sql
│   ├── 06_data_validation.sql
│   ├── 07_truncate_analytics_tables.sql
├── .gitignore
├── README.md
└── requirements.txt
```

## How to Run

### Prerequisites

- Python 3.10 or newer
- PostgreSQL
- Kaggle Olist dataset CSV files

### 1. Clone the repository and enter the project directory

```powershell
git clone <repository-url>
cd ecommerce-etl
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the activation script, use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Add the dataset

Download the Olist dataset from Kaggle and copy the four files listed in the [Dataset](#dataset) section into `data/`.

### 5. Configure PostgreSQL

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce
DB_USER=postgres
DB_PASSWORD=your_password
```

The database user must be able to create schemas and tables in the target database.

### 6. Test the database connection

```powershell
python scripts\test_connection.py
```

### 7. Run the complete pipeline

```powershell
python scripts\main.py
```

The command performs extraction, transformation, staging load, analytics schema creation, dimension and fact loads, and validation.