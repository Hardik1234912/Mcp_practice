import os
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "Research Assistant",
    host="0.0.0.0",
    port=8000
)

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


if __name__ == "__main__":
    mcp.run(transport="streamable-http")