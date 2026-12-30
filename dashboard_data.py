
import os
from dotenv import load_dotenv
from fastmcp import Client

load_dotenv()

MCP_SERVER_URL = "https://shopping-chatbot-mcp.onrender.com/mcp"
MCP_AUTH_TOKEN = os.getenv("MCP_AUTH_TOKEN")

if not MCP_AUTH_TOKEN:
    raise RuntimeError("MCP_AUTH_TOKEN is missing!")


async def get_dashboard_data():

    async with Client(
        MCP_SERVER_URL,
        auth=MCP_AUTH_TOKEN
    ) as client:

        overview = await client.call_tool("get_dataset_overview")
        products = await client.call_tool("get_top_products")
        categories = await client.call_tool("get_category_performance")
        customers = await client.call_tool("get_customer_analysis")
        seasonal = await client.call_tool("get_seasonal_analysis")
        discounts = await client.call_tool("get_discount_analysis")
        payments = await client.call_tool("get_payment_analysis")
        locations = await client.call_tool("get_location_analysis")
        reviews = await client.call_tool("get_review_analysis")
        shipping = await client.call_tool("get_shipping_analysis")

        return {
            "overview": overview.structured_content,
            "products": products.structured_content,
            "categories": categories.structured_content,
            "customers": customers.structured_content,
            "seasonal": seasonal.structured_content,
            "discounts": discounts.structured_content,
            "payments": payments.structured_content,
            "locations": locations.structured_content,
            "reviews": reviews.structured_content,
            "shipping": shipping.structured_content
        }
