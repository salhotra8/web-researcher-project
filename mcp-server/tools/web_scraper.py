import httpx
from bs4 import BeautifulSoup
from readability import Document

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; MCPBot/1.0; +https://example.com/bot-info)"
    )
}

async def scrape_webpage(url: str) -> dict:
    async with httpx.AsyncClient(
        headers=DEFAULT_HEADERS,
        timeout=15.0,
        follow_redirects=True
    ) as client:
        response = await client.get(url)
        response.raise_for_status()

    html = response.text

    # Extract main article content
    doc = Document(html)
    cleaned_html = doc.summary()

    soup = BeautifulSoup(cleaned_html, "html.parser")

    # Remove junk
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    text = " ".join(soup.get_text().split())

    return {
        "url": url,
        "title": doc.title(),
        "content": text[:20_000]  # safety cap for LLMs
    }