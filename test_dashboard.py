
import asyncio
from dashboard_data import get_dashboard_data


async def main():
    print("Connecting to MCP server...")

    data = await get_dashboard_data()

    print("\nDASHBOARD DATA TEST")

    for section, result in data.items():
        print(f"\n{section.upper()}:")
        print(result)


if __name__ == "__main__":
    asyncio.run(main())