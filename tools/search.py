
import os

from dotenv import load_dotenv
from tavily import TavilyClient


load_dotenv()

api_key = os.getenv("TAVILY_API_KEY")

if not api_key:
    raise ValueError("TAVILY_API_KEY is missing from .env")


client = TavilyClient(api_key=api_key)


def search_web(query: str, max_results: int = 5):
    """
    Search the web using Tavily.
    Prefer English-language research sources.
    """

    english_query = (
        f"{query} "
        "Prefer English-language articles, documentation, "
        "technical blogs, and research papers."
    )

    response = client.search(
        query=english_query,
        max_results=max_results
    )

    return response.get("results", [])


if __name__ == "__main__":

    query = "LangChain vs LangGraph"

    results = search_web(query)

    for result in results:

        print("\nTITLE:", result.get("title"))
        print("URL:", result.get("url"))
        print("CONTENT:", result.get("content"))
        print("SCORE:", result.get("score"))

        print("-" * 60)
