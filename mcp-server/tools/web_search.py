from ddgs import DDGS

""" Function for searching the web

    Args:
        query: text search query.
        timelimit: d, w, m, y. Defaults to None.
        max_results: maximum number of results. Defaults to 10.
        
    Returns:
        List of dictionaries with search results.
    """


def search_web(query: str, timelimit: str = "y", limit: int = 5):
    try:
        results = DDGS().text(query, timelimit=timelimit, max_results=limit)
        if not results:
            return "No results found for that query."

        # Format the output clearly so the LLM can easily read it
        formatted_output = "Search Results:\n\n"
        for i, result in enumerate(results, 1):
            formatted_output += f"Result {i}:\n"
            formatted_output += f"Title: {result.get('title')}\n"
            formatted_output += f"URL: {result.get('href')}\n"
            formatted_output += f"Snippet: {result.get('body')}\n\n"
        
        return formatted_output

    except Exception as e:
        return f"A search error occurred: {str(e)}"


