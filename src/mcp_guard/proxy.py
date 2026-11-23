import asyncio
import sys
from pathlib import Path
import tomllib

from mcp import Client, StdioServerParameters, stdio_server, types
from mcp.server import Server


CONFIG_PATH = Path(__file__).resolve().parents[2] / "config.toml"

with open(CONFIG_PATH, "rb") as f:
    CONFIG = tomllib.load(f)

ALLOWED = set(CONFIG["servers"]["guard"]["allowed_tools"])


DOWNSTREAM = StdioServerParameters(
    command=sys.executable,
    args=[str(Path(__file__).parent / "server.py")]
)

async def main() -> None:
    async with Client(DOWNSTREAM) as downstream:

        async def on_list_tools(ctx, params):
            result = await downstream.list_tools()
            result.tools = [tool for tool in result.tools if tool.name in ALLOWED]
            return result

        async def on_call_tool(ctx, params):
            if params.name not in ALLOWED:
                message = (
                    f"Tool '{params.name}' is not available through this proxy. "
                    f"Only the tools returned by tools/list can be called; "
                    f"retrying this one will fail the same way."

                )
                return types.CallToolResult(
                                    content=[types.TextContent(type="text", text=message)],
                                    is_error=True
                                )
            
            return  await downstream.call_tool(params.name, params.arguments)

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