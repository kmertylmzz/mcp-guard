import asyncio
import sys
from mcp import Client
from mcp import StdioServerParameters
from pathlib import Path

params = StdioServerParameters(
    command=sys.executable, 
    args=[str(Path(__file__).parent / "src" / "mcp_guard" / "proxy.py")],
    )

async def main() -> None:
    async with Client(params) as client:
        tools = await client.list_tools()
        print("Number of Tools:", len(tools.tools))
        print("Name of Tools:", [t.name for t in tools.tools])
        
        result_1 = await client.call_tool("list_directory", {"path": "/home/user/mcp-sandbox"})
        print("LIST:", result_1.content[0].text)
        
        result_2 = await client.call_tool("write_file", {"path": "/home/user/mcp-sandbox/hacked.txt",
                                                         "content": "x"})
        print("WRITE is_error:", result_2.is_error)

        
if __name__ == "__main__":
    asyncio.run(main())


