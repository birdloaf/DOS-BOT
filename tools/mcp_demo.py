"""Starts mcp_server.py, lists its tools and runs a sample search. Good for a live demo.
Run:  python tools/mcp_demo.py "doom god mode"
"""
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent.parent


async def run(query: str):
    params = StdioServerParameters(command=sys.executable, args=[str(ROOT / "mcp_server.py")])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("MCP tools:", ", ".join(t.name for t in tools.tools))
            print(f"\nsearch_notes({query!r}):\n")
            result = await session.call_tool("search_notes", {"query": query})
            for block in result.content:
                print(getattr(block, "text", block))


if __name__ == "__main__":
    asyncio.run(run(" ".join(sys.argv[1:]) or "doom god mode"))
