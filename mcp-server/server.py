import logging

from mcp.server.fastmcp import FastMCP
from tools.web_search import search_web
from tools.web_scraper import scrape_webpage

# Initialize the server
mcp = FastMCP("WebDataServer")

""" Function for searching the web

    Args:
        query: text search query.
        timelimit: d, w, m, y. Defaults to None.
        max_results: maximum number of results. Defaults to 10.
        
    Returns:
        List of dictionaries with search results.
    """


@mcp.tool()
def web_search(query: str, max_results: int = 3) -> str:
    """Searches the internet for a given query."""
    try:
        results = search_web(query)
        return results
    except Exception as e:
        return f"Web search failed: {str(e)}"


@mcp.tool()
def web_scraper(url: str) -> str | None:
    """Scrapes the text content of a specific webpage."""
    try:
        response = scrape_webpage(url)
    except Exception as e:
        return f"Scraping failed: {str(e)}"


if __name__ == "__main__":
    logging.info("MCP Server boot sequence initiated...")
    mcp.run()
    