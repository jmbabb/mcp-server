from mcp.server.fastmcp import FastMCP
from duckduckgo_search import DDGS

# Create an MCP server
mcp = FastMCP("DuckDuckGo Search")

@mcp.tool()
def search_duckduckgo(query: str, max_results: int = 5) -> str:
    """
    Search DuckDuckGo for the given query.

    Args:
        query: The search term to look up.
        max_results: The maximum number of results to return.
    """
    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=max_results))
        if not results:
            return "No results found."
        
        response = []
        for result in results:
            title = result.get("title")
            href = result.get("href")
            body = result.get("body")
            response.append(f"Title: {title}\nURL: {href}\nSnippet: {body}\n")
        
        return "\n---\n".join(response)

if __name__ == "__main__":
    mcp.run()
