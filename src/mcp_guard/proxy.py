import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters, stdio_server
from mcp.server import Server

DOWNSTREAM = StdioServerParameters(
    command=sys.executable,
    args=[str(Path(__file__).parent / "server.py")]
)

async def main() -> None:
    async with Client(DOWNSTREAM) as downstream:

        async def on_list_tools(ctx, params):
            tools = await downstream.list_tools()
            return tools

        async def on_call_tool(ctx, params):
            result = await downstream.call_tool(params.name, params.arguments)
            return result

        server = Server(
            "guard-proxy",
            on_list_tools=on_list_tools,
            on_call_tool=on_call_tool
        )

        async with stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                server.create_initialization_options(),
            )

if __name__ == "__main__":
    asyncio.run(main())