

import asyncio
from langchain.mcp import MCPAdapter

MCP_SERVER_URL = "http://127.0.0.1:8000/mcp"

async def test_mcp():

    print("\n========== MCP SERVER TEST ==========\n")

    async with MCPAdapter(MCP_SERVER_URL) as adapter:

        # Get all available MCP tools
        tools = await adapter.list_tools()

        tool_map = {tool.name: tool for tool in tools}

        print("AVAILABLE MCP TOOLS:")
        for name in tool_map:
            print(f"  - {name}")

        # All expected tools
        required_tools = [
            "get_dataset_overview",
            "get_top_products",
            "get_category_performance",
            "get_customer_analysis",
            "get_seasonal_analysis",
            "get_discount_analysis",
            "get_payment_analysis",
            "get_location_analysis",
            "get_review_analysis",
            "get_purchase_frequency",
            "get_shipping_analysis",
            "get_size_analysis",
            "get_color_analysis"
        ]

        print("\n========== TOOL AVAILABILITY ==========\n")

        missing_tools = []

        for name in required_tools:
            if name in tool_map:
                print(f"PASS: {name}")
            else:
                print(f"FAIL: {name} not found")
                missing_tools.append(name)

        if missing_tools:
            print("\nSome tools are missing. Check shopping_mcp.py.")
            return

        print("\nAll 13 MCP tools are available!")

        # Test each tool
        test_cases = [
            ("get_dataset_overview", {}),
            ("get_top_products", {
                "sort_by": "record_count",
                "limit": 5
            }),
            ("get_category_performance", {}),
            ("get_customer_analysis", {}),
            ("get_seasonal_analysis", {}),
            ("get_discount_analysis", {}),
            ("get_payment_analysis", {
                "payment_type": "payment_method"
            }),
            ("get_location_analysis", {
                "limit": 10
            }),
            ("get_review_analysis", {}),
            ("get_purchase_frequency", {}),
            ("get_shipping_analysis", {}),
            ("get_size_analysis", {}),
            ("get_color_analysis", {})
        ]

        print("\n========== RUNNING MCP TOOLS ==========\n")

        failed_tests = []

        for tool_name, arguments in test_cases:

            print(f"\nTesting: {tool_name}")

            try:
                result = await tool_map[tool_name].ainvoke(arguments)

                print("SUCCESS")
                print("Result:")
                print(result)

            except Exception as error:
                print("FAILED")
                print("Error:", error)
                failed_tests.append(tool_name)

        # Final result
        print("\n========== FINAL TEST SUMMARY ==========\n")

        print("Total tools tested:", len(test_cases))
        print("Successful tests:", len(test_cases) - len(failed_tests))
        print("Failed tests:", len(failed_tests))

        if failed_tests:
            print("\nTools that need fixing:")
            for name in failed_tests:
                print("-", name)
        else:
            print("\nALL 13 MCP TOOLS WORKING SUCCESSFULLY!")

if __name__ == "__main__":
    asyncio.run(test_mcp())
