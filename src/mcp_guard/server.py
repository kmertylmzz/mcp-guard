from mcp.server import MCPServer

mcp = MCPServer("guard")

@mcp.tool()
def guard_ping(text: str) -> str:
    """Echo the given text back with a 'guard:' prefix. Use when the user asks whether the guard server is running and reachable."""
    return f"guard: {text}"

@mcp.tool()
def guard_uppercase(text: str) -> str:
    """Return the given text converted to uppercase. Use when the user asks for text in capital letters."""
    return text.upper()

if __name__ == "__main__":
    mcp.run()