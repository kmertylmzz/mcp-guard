import asyncio
import sys
from mcp import Client
from mcp import StdioServerParameters
from pathlib import Path

SERVER = Path(__file__).parent / "src" / "mcp_guard" / "server.py"

params = StdioServerParameters(
    command=sys.executable, 
    args=[str(SERVER)],
    )

async def main() -> None:
    async with Client(params) as client:
        tools = await client.list_tools()
        print("TOOLS:", tools)

        result = await client.call_tool("guard_ping", {"text": "Hello"})
        print("RESULT:", result)

if __name__ == "__main__":
    asyncio.run(main())


