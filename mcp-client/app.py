import asyncio
from mcp_runner import run_agent


async def main():
    try:
        await run_agent()
    except Exception as e:
        pass


if __name__ == "__main__":
    asyncio.run(main())
