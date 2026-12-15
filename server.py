import inspect
import sys

from mcp.server.fastmcp import FastMCP

import tools

# 3rd argument = total number of tools (6 real ones, the rest are decoys)
total = int(sys.argv[2]) if len(sys.argv) > 2 else 6
TOOLS = tools.TOOLS + tools.decoys(total - 6)

BY_NAME = {f.__name__: f for f in TOOLS}
mcp = FastMCP("mini-goliath")


def catalog_list() -> str:
    """List every available tool with a one-line summary."""
    return "\n".join(f"{n}: {f.__doc__}" for n, f in BY_NAME.items())


def catalog_describe(name: str) -> str:
    """Show the arguments and description of one tool."""
    f = BY_NAME.get(name)
    return f"{name}{inspect.signature(f)}\n{f.__doc__}" if f else f"Unknown tool '{name}'"


def catalog_call(name: str, args: dict) -> str:
    """Run one tool with the given arguments."""
    f = BY_NAME.get(name)
    return str(f(**args)) if f else f"Unknown tool '{name}'"


# "flat" = every tool exposed (baseline); "catalog" = the 3-call design
mode = sys.argv[1] if len(sys.argv) > 1 else "catalog"
for f in TOOLS if mode == "flat" else [catalog_list, catalog_describe, catalog_call]:
    mcp.tool()(f)

if __name__ == "__main__":
    mcp.run()  # stdio; nothing may print to stdout