
import httpx
import trafilatura


def extract_article(url: str):

    try:
        response = httpx.get(
            url,
            timeout=20,
            follow_redirects=True,
            headers={
                "User-Agent": "ResearchAgent/1.0"
            }
        )

        response.raise_for_status()

        content = trafilatura.extract(
            response.text,
            include_comments=False,
            include_tables=True
        )

        return content

    except httpx.HTTPError as error:
        print(f"HTTP error: {error}")
        return None
