import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():

    url = "http://127.0.0.1:8000/mcp"

    async with streamablehttp_client(url) as (read, write, _):

        async with ClientSession(read, write) as session:

            await session.initialize()

            tools = await session.list_tools()

            for tool in tools.tools:
                print("Tool:", tool.name)

            result = await session.call_tool(
                "add",
                arguments={"a": 50, "b": 20}
            )

            print("Result:", result.content[0].text)


asyncio.run(main())