import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


SANDBOX = Path.home() / "mcp-sandbox"

params = StdioServerParameters(
    command=sys.executable, 
    args=[str(Path(__file__).parent / "src" / "mcp_guard" / "proxy.py")],
    )

async def main() -> None:
    async with Client(params) as client:
        tools = await client.list_tools()
        print("Number of Tools:", len(tools.tools))
        print("Name of Tools:", [t.name for t in tools.tools])
        
        result_1 = await client.call_tool("list_directory", {"path": str(SANDBOX)})
        print("LIST:", result_1.content[0].text)
        
        result_2 = await client.call_tool("write_file", {"path": str(SANDBOX / "should-not-exists.txt"), "content": "x"})
        print("WRITE is_error:", result_2.is_error)

        
if __name__ == "__main__":
    asyncio.run(main())


