import os
from dotenv import load_dotenv
from tavily import TavilyClient
from azure.data.tables import TableClient
from uuid import uuid4

load_dotenv()
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Research Assistant")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b

@mcp.resource("research://info")
def get_info() -> str:
    return "This is an AI Research Assistant."

@mcp.prompt()
def research_prompt(topic: str) -> str:
    return f"Research and summarize {topic}"

@mcp.tool()
def search_web(query: str) -> dict:
    """Search the internet for information."""

    tavily = TavilyClient(
        api_key=os.getenv("TAVILY_API_KEY")
    )

    return tavily.search(query=query, max_results=3)

table = TableClient.from_connection_string(
    conn_str=os.getenv(
        "AZURE_STORAGE_CONNECTION_STRING"
    ),
    table_name="Research"
)


@mcp.tool()
def save_research(topic: str, summary: str) -> str:
    """Save research information to Azure."""

    record_id = str(uuid4())

    table.create_entity({
        "PartitionKey": "research",
        "RowKey": record_id,
        "topic": topic,
        "summary": summary
    })

    return f"Research saved. ID: {record_id}"


@mcp.tool()
def get_research() -> list[dict]:
    """Retrieve all saved research records."""

    return [
        dict(entity)
        for entity in table.list_entities()
    ]


@mcp.tool()
def delete_research(record_id: str) -> str:
    """Delete a research record using its ID."""

    table.delete_entity(
        partition_key="research",
        row_key=record_id
    )

    return "Research deleted."


if __name__ == "__main__":
    mcp.run(transport="stdio")