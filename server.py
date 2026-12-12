# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "mcp>=1.2.0,<2",
#   "ddgs>=9.0.0",
# ]
# ///
"""DuckDuckGo MCP server.

Exposes DuckDuckGo web and news search as MCP tools over stdio.
Run with:  uv run server.py   (dependencies install automatically)
"""

from mcp.server.fastmcp import FastMCP
from ddgs import DDGS
from ddgs.exceptions import DDGSException

mcp = FastMCP(
    "duckduckgo",
    instructions="Search the web and news via DuckDuckGo. Use the `search` tool for general web results and `news` for recent news headlines.",
)


def _run_search(kind: str, query: str, max_results: int, region: str,
               safesearch: str, timelimit, backend: str) -> list[dict]:
    max_results = max(1, min(max_results, 50))
    kwargs = dict(region=region, safesearch=safesearch, max_results=max_results)
    if timelimit:
        kwargs["timelimit"] = timelimit
    if backend and backend != "auto":
        kwargs["backend"] = backend
    try:
        with DDGS() as ddgs:
            results = list(getattr(ddgs, kind)(query, **kwargs))
    except DDGSException as e:
        return [{"error": f"Search failed: {e}",
                 "hint": "Try a different backend or retry; DuckDuckGo may be rate-limiting."}]
    return [
        {
            "title": r.get("title"),
            "url": r.get("href") or r.get("url"),
            "snippet": r.get("body"),
            **({"date": r.get("date"), "source": r.get("source")} if kind == "news" else {}),
        }
        for r in results
    ]


@mcp.tool()
def search(
    query: str,
    max_results: int = 10,
    region: str = "wt-wt",
    safesearch: str = "moderate",
    timelimit: str | None = None,
    backend: str = "auto",
) -> list[dict]:
    """Search the web with DuckDuckGo.

    Args:
        query: The search query string.
        max_results: Maximum number of results to return (1-50).
        region: Region code for results, e.g. "wt-wt" (worldwide), "us-en", "uk-en".
        safesearch: SafeSearch level: "on", "moderate", or "off".
        timelimit: Optional time filter: "d" (day), "w" (week), "m" (month), "y" (year).
        backend: Search backend, e.g. "auto", "duckduckgo", "brave", "startpage", "mojeek", "yahoo".
    """
    return _run_search("text", query, max_results, region, safesearch, timelimit, backend)


@mcp.tool()
def news(
    query: str,
    max_results: int = 10,
    region: str = "us-en",
    safesearch: str = "moderate",
    timelimit: str | None = None,
    backend: str = "auto",
) -> list[dict]:
    """Search DuckDuckGo News for recent articles.

    Args:
        query: The news query string.
        max_results: Maximum number of articles to return (1-50).
        region: Region code, e.g. "us-en", "uk-en", "wt-wt" (worldwide).
        safesearch: SafeSearch level: "on", "moderate", or "off".
        timelimit: Optional time filter: "d", "w", "m", or "y".
        backend: Search backend, e.g. "auto", "duckduckgo", "brave", "startpage", "mojeek", "yahoo".
    """
    return _run_search("news", query, max_results, region, safesearch, timelimit, backend)


if __name__ == "__main__":
    mcp.run()