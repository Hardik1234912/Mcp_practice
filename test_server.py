import sys
import pytest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@pytest.mark.asyncio
@pytest.mark.parametrize("query,expected", [
    ("What is the capital of France?", "Paris"),
    ("What is the capital of India?", "New Delhi"),
    ("Who developed Python?", "Guido van Rossum")
])
async def test_search_web(query, expected):

    params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).parent / "server.py")]
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                "search_web",
                arguments={"query": query}
            )

            assert not result.isError

            assert expected.lower() in result.content[0].text.lower()