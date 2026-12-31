import os
import sys
import json
import asyncio

from pathlib import Path
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()

project = AIProjectClient(
    endpoint=os.getenv("AZURE_AI_PROJECT_ENDPOINT"),
    credential=DefaultAzureCredential()
)

llm = project.get_openai_client()

model = os.getenv("AZURE_AI_MODEL_DEPLOYMENT_NAME")

server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(Path(__file__).parent / "server.py")]
)


async def main():

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            # 1. Discover MCP tools
            available = await session.list_tools()

            # 2. Convert MCP schemas into LLM tool schemas
            tools = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.inputSchema
                    }
                }
                for tool in available.tools
            ]

            question = input("You: ")

            messages = [
                {"role": "user", "content": question}
            ]

            # 3. Send question and tools to LLM
            response = llm.chat.completions.create(
                model=model,
                messages=messages,
                tools=tools
            )

            message = response.choices[0].message
            messages.append(message)

            # 4. Execute tools requested by LLM
            if message.tool_calls:

                for call in message.tool_calls:

                    name = call.function.name
                    args = json.loads(call.function.arguments)

                    print("Calling MCP tool:", name)

                    result = await session.call_tool(
                        name, arguments=args
                    )

                    messages.append({
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": result.model_dump_json()
                    })

                # 5. Send tool results back to LLM
                response = llm.chat.completions.create(
                    model=model,
                    messages=messages
                )

            print("AI:", response.choices[0].message.content)


asyncio.run(main())