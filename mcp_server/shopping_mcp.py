import os
import sqlite3

from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastmcp import FastMCP
from fastmcp.server.auth import StaticTokenVerifier

# Load environment variables from .env
load_dotenv()

# Read authentication token
auth_token = os.environ.get("MCP_AUTH_TOKEN")

if not auth_token:
    raise RuntimeError("MCP_AUTH_TOKEN environment variable is missing!")

# Configure authentication
auth = StaticTokenVerifier(
    tokens={
        auth_token: {
            "client_id": "shopping-chatbot",
            "scopes": ["shopping:read"]
        }
    },
    required_scopes=["shopping:read"]
)

# Create authenticated MCP server
mcp = FastMCP("Shopping Trends Analytics", auth=auth)

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "shopping.db"
def run_query(query, parameters=()):

    if not DB_PATH.exists():
        raise FileNotFoundError(
            "Shopping database not found!"
        )

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA query_only = ON")

    try:

        result = connection.execute(
            query,
            parameters
        ).fetchall()

        return [dict(row) for row in result]

    finally:

        connection.close()

@mcp.tool
def get_dataset_overview() -> dict:
    """
    Get an overview of the shopping dataset.
    """

    query = """
        SELECT

            COUNT(*) AS total_records,

            COUNT(DISTINCT customer_id)
            AS unique_customers,

            ROUND(
                SUM(purchase_amount_usd), 2
            ) AS total_purchase_amount,

            ROUND(
                AVG(purchase_amount_usd), 2
            ) AS average_purchase_amount,

            ROUND(
                AVG(review_rating), 2
            ) AS average_review_rating,

            COUNT(DISTINCT category)
            AS total_categories,

            COUNT(DISTINCT item_purchased)
            AS total_products

        FROM shopping_data
    """

    return run_query(query)[0]

@mcp.tool
def get_top_products(
    sort_by: Literal[
        "record_count",
        "total_spend"
    ] = "record_count",
    limit: int = 5
) -> list[dict]:

    """
    Find top products based on customer records
    or total purchase amount.
    """

    if not 1 <= limit <= 20:
        raise ValueError(
            "Limit must be between 1 and 20."
        )

    order_column = {
        "record_count": "record_count",
        "total_spend": "total_purchase_amount"
    }[sort_by]

    query = f"""
        SELECT

            item_purchased,

            COUNT(*) AS record_count,

            ROUND(
                SUM(purchase_amount_usd), 2
            ) AS total_purchase_amount,

            ROUND(
                AVG(purchase_amount_usd), 2
            ) AS average_purchase_amount

        FROM shopping_data

        GROUP BY item_purchased

        ORDER BY {order_column} DESC

        LIMIT ?
    """

    return run_query(query, (limit,))

@mcp.tool
def get_category_performance() -> list[dict]:

    """
    Compare product categories by spending.
    """

    query = """
        SELECT

            category,

            COUNT(*) AS record_count,

            ROUND(
                SUM(purchase_amount_usd), 2
            ) AS total_spending,

            ROUND(
                AVG(purchase_amount_usd), 2
            ) AS average_spending

        FROM shopping_data

        GROUP BY category

        ORDER BY total_spending DESC
    """

    return run_query(query)

@mcp.tool
def get_customer_analysis() -> list[dict]:
    """
    Analyse customer spending by age group and gender.
    """

    query = """
        SELECT

            CASE

                WHEN age BETWEEN 18 AND 24
                    THEN '18-24'

                WHEN age BETWEEN 25 AND 34
                    THEN '25-34'

                WHEN age BETWEEN 35 AND 44
                    THEN '35-44'

                WHEN age BETWEEN 45 AND 54
                    THEN '45-54'

                ELSE '55+'

            END AS age_group,

            gender,

            COUNT(*) AS customer_records,

            ROUND(
                AVG(purchase_amount_usd), 2
            ) AS average_spending,

            ROUND(
                SUM(purchase_amount_usd), 2
            ) AS total_spending

        FROM shopping_data

        GROUP BY age_group, gender

        ORDER BY age_group
    """

    return run_query(query)

@mcp.tool
def get_seasonal_analysis() -> list[dict]:
    """
    Analyse shopping spending by season.
    """

    query = """
        SELECT

            season,

            COUNT(*) AS record_count,

            ROUND(
                SUM(purchase_amount_usd), 2
            ) AS total_spending,

            ROUND(
                AVG(purchase_amount_usd), 2
            ) AS average_spending

        FROM shopping_data

        GROUP BY season

        ORDER BY total_spending DESC
    """

    return run_query(query)

@mcp.tool
def get_discount_analysis() -> list[dict]:
    """
    Analyse spending based on discount
    and promotional code usage.
    """

    query = """
        SELECT

            discount_applied,

            promo_code_used,

            COUNT(*) AS record_count,

            ROUND(
                AVG(purchase_amount_usd), 2
            ) AS average_spending,

            ROUND(
                SUM(purchase_amount_usd), 2
            ) AS total_spending

        FROM shopping_data

        GROUP BY
            discount_applied,
            promo_code_used

        ORDER BY average_spending DESC
    """

    return run_query(query)

@mcp.tool
def get_payment_analysis(
    payment_type: Literal[
        "payment_method",
        "preferred_payment_method"
    ] = "payment_method"
) -> list[dict]:
    """
    Analyse actual and preferred payment methods.
    """

    column = {
        "payment_method": "payment_method",
        "preferred_payment_method": "preferred_payment_method"
    }[payment_type]

    query = f"""
        SELECT

            {column} AS payment_type,

            COUNT(*) AS record_count,

            ROUND(
                SUM(purchase_amount_usd), 2
            ) AS total_spending

        FROM shopping_data

        GROUP BY {column}

        ORDER BY record_count DESC
    """

    return run_query(query)

@mcp.tool
def get_location_analysis(
    limit: int = 10
) -> list[dict]:
    """
    Analyse shopping spending by location.
    """

    if not 1 <= limit <= 50:
        raise ValueError("Limit must be between 1 and 50.")

    query = """
        SELECT

            location,

            COUNT(*) AS record_count,

            ROUND(
                SUM(purchase_amount_usd), 2
            ) AS total_spending,

            ROUND(
                AVG(purchase_amount_usd), 2
            ) AS average_spending

        FROM shopping_data

        GROUP BY location

        ORDER BY total_spending DESC

        LIMIT ?
    """

    return run_query(query, (limit,))

@mcp.tool
def get_review_analysis() -> list[dict]:
    """
    Analyse average customer ratings by category.
    """

    query = """
        SELECT

            category,

            COUNT(*) AS review_count,

            ROUND(
                AVG(review_rating), 2
            ) AS average_rating

        FROM shopping_data

        GROUP BY category

        ORDER BY average_rating DESC
    """

    return run_query(query)

@mcp.tool
def get_purchase_frequency() -> list[dict]:
    """
    Analyse customer shopping frequency.
    """

    query = """
        SELECT

            frequency_of_purchases,

            COUNT(*) AS customer_records,

            ROUND(
                AVG(purchase_amount_usd), 2
            ) AS average_spending

        FROM shopping_data

        GROUP BY frequency_of_purchases

        ORDER BY customer_records DESC
    """

    return run_query(query)


@mcp.tool
def get_shipping_analysis() -> list[dict]:
    """
    Analyse shipping type preferences and spending.
    """

    query = """
        SELECT

            shipping_type,

            COUNT(*) AS customer_records,

            ROUND(
                SUM(purchase_amount_usd), 2
            ) AS total_spending,

            ROUND(
                AVG(purchase_amount_usd), 2
            ) AS average_spending

        FROM shopping_data

        GROUP BY shipping_type

        ORDER BY customer_records DESC
    """

    return run_query(query)


@mcp.tool
def get_size_analysis() -> list[dict]:
    """
    Analyse customer preferences for product sizes.
    """

    query = """
        SELECT

            size,

            COUNT(*) AS customer_records,

            ROUND(
                SUM(purchase_amount_usd), 2
            ) AS total_spending,

            ROUND(
                AVG(purchase_amount_usd), 2
            ) AS average_spending

        FROM shopping_data

        GROUP BY size

        ORDER BY customer_records DESC
    """

    return run_query(query)


@mcp.tool
def get_color_analysis() -> list[dict]:
    """
    Analyse customer preferences for product colours.
    """

    query = """
        SELECT

            color,

            COUNT(*) AS customer_records,

            ROUND(
                SUM(purchase_amount_usd), 2
            ) AS total_spending,

            ROUND(
                AVG(purchase_amount_usd), 2
            ) AS average_spending

        FROM shopping_data

        GROUP BY color

        ORDER BY customer_records DESC
    """

    return run_query(query)

@mcp.tool
def calculate_discount_scenario(discount_rate: float = 0.10):
    """
    Calculate the hypothetical effect of a discount
    on total recorded spending.

    This calculation assumes the number of records
    remains unchanged.
    """

    if not 0 <= discount_rate <= 1:
        return {"error": "Discount rate must be between 0 and 1."}

    query = """
        SELECT
            COUNT(*) AS total_records,
            SUM(purchase_amount_usd) AS current_total_spending
        FROM shopping_data
    """

    result = run_query(query)

    total_records = result[0]["total_records"]
    current_total = float(result[0]["current_total_spending"])

    discount_amount = current_total * discount_rate
    new_total = current_total - discount_amount

    current_average = current_total / total_records
    new_average = new_total / total_records

    return {
        "discount_rate": discount_rate * 100,
        "total_records": total_records,
        "current_total_spending": round(current_total, 2),
        "discount_amount": round(discount_amount, 2),
        "new_total_spending": round(new_total, 2),
        "current_average_spending": round(current_average, 2),
        "new_average_spending": round(new_average, 2),
        "assumption": "Record count remains unchanged.",
        "limitation": "Actual profit impact and customer behaviour cannot be determined from this dataset."
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))

    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=port
    )

