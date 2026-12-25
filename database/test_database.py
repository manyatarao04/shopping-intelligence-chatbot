
import sqlite3

from pathlib import Path


DB_PATH = (
    Path(__file__).resolve().parent
    / "shopping.db"
)


connection = sqlite3.connect(DB_PATH)

result = connection.execute(
    "SELECT COUNT(*) FROM shopping_data"
)

print("Total records:", result.fetchone()[0])

result = connection.execute(
    "PRAGMA table_info(shopping_data)"
)

print("\nDATABASE COLUMNS:")

for column in result.fetchall():
    print(column[1])

result = connection.execute(
    "SELECT * FROM shopping_data LIMIT 5"
)

print("\nFIRST FIVE RECORDS:")

for row in result.fetchall():
    print(row)

result = connection.execute(
    """
    SELECT SUM(purchase_amount_usd)
    FROM shopping_data
    """
)

print(
    "\nTotal Purchase Amount:",
    result.fetchone()[0]
)


connection.close()
