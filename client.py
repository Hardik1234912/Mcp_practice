import asyncio
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(Path(__file__).resolve().parent / "server.py")]
)


async def main():

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # Discover tools
            tools = await session.list_tools()

            for tool in tools.tools:
                print("Tool:", tool.name)

            # Execute tool
            result = await session.call_tool(
                "add",
                arguments={"a": 10, "b": 20}
            )

            print("Result:", result.content[0].text)

            # Read resource
            resource = await session.read_resource(
                "research://info"
            )

            print("Resource:", resource.contents[0].text)

            # Get prompt
            prompt = await session.get_prompt(
                "research_prompt",
                arguments={"topic": "Agentic AI"}
            )

            print("Prompt:", prompt.messages[0].content.text)


asyncio.run(main())