
import pandas as pd
import sqlite3
import re

from pathlib import Path


# 1. Locate the CSV file
BASE_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = BASE_DIR / "data" / "shopping_dataset.csv"

DB_PATH = BASE_DIR / "database" / "shopping.db"


# 2. Check whether the CSV exists
if not CSV_PATH.exists():
    raise FileNotFoundError(
        f"CSV file not found: {CSV_PATH}"
    )


# 3. Read the CSV dataset
df = pd.read_csv(CSV_PATH)

print("CSV file read successfully!")

print("Original shape:", df.shape)


# 4. Clean the column names
def clean_column_name(column):

    column = column.strip().lower()

    column = re.sub(
        r"[^a-z0-9]+",
        "_",
        column
    )

    return column.strip("_")


df.columns = [
    clean_column_name(column)
    for column in df.columns
]


# 5. Check required columns
required_columns = [
    "customer_id",
    "age",
    "gender",
    "item_purchased",
    "category",
    "purchase_amount_usd",
    "location",
    "size",
    "color",
    "season",
    "review_rating",
    "subscription_status",
    "payment_method",
    "shipping_type",
    "discount_applied",
    "promo_code_used",
    "previous_purchases",
    "preferred_payment_method",
    "frequency_of_purchases"
]

missing_columns = (
    set(required_columns) - set(df.columns)
)

if missing_columns:
    raise ValueError(
        f"Missing columns: {missing_columns}"
    )


# 6. Remove completely duplicate rows
df = df.drop_duplicates()


# 7. Create the SQLite database
connection = sqlite3.connect(DB_PATH)

try:

    # 8. Import data into SQL
    df.to_sql(
        "shopping_data",
        connection,
        if_exists="replace",
        index=False
    )

    # 9. Count imported records
    result = connection.execute(
        "SELECT COUNT(*) FROM shopping_data"
    )

    row_count = result.fetchone()[0]

    print("\nDatabase created successfully!")

    print("Imported records:", row_count)

    print("Database location:", DB_PATH)

finally:

    connection.close()
