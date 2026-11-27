import asyncio
import sys
from pathlib import Path
import tomllib
import uuid

from mcp import Client, StdioServerParameters, stdio_server, types
from mcp.server import Server
from mcp_guard.audit import ensure_log_writable, append_record

SESSION_ID = uuid.uuid4().hex

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config.toml"
if not CONFIG_PATH.is_file():
    raise FileNotFoundError("config.toml not found. Copy config.example.toml to config.toml.")

PROJECT_ROOT = CONFIG_PATH.parent

with open(CONFIG_PATH, "rb") as f:
    CONFIG = tomllib.load(f)


SERVER = CONFIG["servers"]["guard"]
ALLOWED = set(SERVER["allowed_tools"])


def expand(value: str) -> str:
    return (value
            .replace("{python}", sys.executable)
            .replace("{root}", str(PROJECT_ROOT))
            .replace("{home}", str(Path.home())))

LOG_PATH = Path(expand(CONFIG["audit"]["path"]))

try:
    ensure_log_writable(LOG_PATH)
except OSError as e:
    sys.exit(f"Cannot open the audit log at {LOG_PATH}: {e}")


DOWNSTREAM = StdioServerParameters(
    command=expand(SERVER["command"]),
    args=[expand(a) for a in SERVER["args"]],
)

async def main() -> None:
    async with Client(DOWNSTREAM) as downstream:

        async def on_list_tools(ctx, params):
            result = await downstream.list_tools()
            all_tool_names = {tool.name for tool in result.tools}
            result.tools = [tool for tool in result.tools if tool.name in ALLOWED]
            returned = {tool.name for tool in result.tools}

            record = {
                "event": "tools_list", 
                "session": SESSION_ID,
                "server": "guard",
                "returned": sorted(returned),
                "hidden": sorted(all_tool_names - ALLOWED),
                "missing": sorted(ALLOWED - all_tool_names)
            }
            
            append_record(log_path=LOG_PATH, record=record)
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