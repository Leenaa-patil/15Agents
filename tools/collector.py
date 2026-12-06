
import asyncio
import re

from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

from tools.search import search_web
from tools.extractor import extract_article


TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid",
    "ref",
    "source",
}


def contains_non_english_script(text: str) -> bool:
    """
    Detect CJK characters in a source title.
    This is a lightweight title filter, not full language detection.
    """

    cjk_pattern = re.compile(
        r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]"
    )

    return bool(cjk_pattern.search(text or ""))


def normalize_url(url: str) -> str:
    """Normalize a URL for duplicate detection."""

    if not url:
        return ""

    try:
        parsed = urlsplit(url.strip())

        hostname = (parsed.hostname or "").lower()

        if hostname.startswith("www."):
            hostname = hostname[4:]

        port = parsed.port

        netloc = hostname

        if port and port not in (80, 443):
            netloc = f"{hostname}:{port}"

        path = parsed.path.rstrip("/")

        query_params = [
            (key, value)
            for key, value in parse_qsl(
                parsed.query,
                keep_blank_values=True
            )
            if key.lower() not in TRACKING_PARAMS
            and not key.lower().startswith("utm_")
        ]

        query = urlencode(sorted(query_params))

        return urlunsplit((
            parsed.scheme.lower(),
            netloc,
            path,
            query,
            ""
        ))

    except (ValueError, TypeError):
        return url.strip().lower()


def normalize_title(title: str) -> str:
    """Normalize a title for duplicate detection."""

    if not title:
        return ""

    title = title.lower()

    title = re.sub(
        r"[^a-z0-9]+",
        " ",
        title
    )

    return " ".join(title.split())


def deduplicate_sources(
    sources: list[dict],
    existing_sources: list[dict] | None = None
) -> list[dict]:
    """Remove duplicate sources by URL and normalized title."""

    seen_urls = set()
    seen_titles = set()

    for source in existing_sources or []:

        url = normalize_url(source.get("url", ""))
        title = normalize_title(source.get("title", ""))

        if url:
            seen_urls.add(url)

        if title:
            seen_titles.add(title)

    unique_sources = []

    for source in sources:

        url = normalize_url(source.get("url", ""))
        title = normalize_title(source.get("title", ""))

        if (
            (url and url in seen_urls)
            or (title and title in seen_titles)
        ):
            print(f"Duplicate skipped: {source.get('title')}")
            continue

        if url:
            seen_urls.add(url)

        if title:
            seen_titles.add(title)

        unique_sources.append(source)

    return unique_sources


async def collect_one(result, semaphore):

    title = result.get("title")
    url = result.get("url")

    if not url:
        return None

    async with semaphore:

        print(f"\nExtracting: {title}")

        try:

            content = await asyncio.to_thread(
                extract_article,
                url
            )

            if not content:
                print(f"Failed: {title}")
                return None

            print(f"Completed: {title}")

            return {
                "title": title,
                "url": url,
                "content": content
            }

        except Exception as error:

            print(f"Error extracting {url}: {error}")
            return None


async def collect_sources(
    query: str,
    max_results: int = 5,
    existing_sources: list[dict] | None = None
):

    search_results = search_web(query, max_results)

    # Prefer English-language source titles.
    filtered_results = []

    for result in search_results:

        title = result.get("title", "")

        if contains_non_english_script(title):
            print(f"Non-English title skipped: {title}")
            continue

        filtered_results.append(result)

    search_results = filtered_results

    # Remove duplicates before downloading article content.
    search_results = deduplicate_sources(
        search_results,
        existing_sources
    )

    semaphore = asyncio.Semaphore(5)

    tasks = [
        collect_one(result, semaphore)
        for result in search_results
    ]

    results = await asyncio.gather(*tasks)

    collected_sources = [
        source for source in results
        if source is not None
    ]

    return deduplicate_sources(
        collected_sources,
        existing_sources
    )


async def main():

    topic = "LangChain vs LangGraph"

    sources = await collect_sources(topic)

    print("\n========== COLLECTION SUMMARY ==========")

    print("Total unique sources:", len(sources))

    for source in sources:

        print("\nTITLE:", source["title"])
        print("URL:", source["url"])
        print("CONTENT LENGTH:", len(source["content"]))
        print("-" * 60)


if __name__ == "__main__":
    asyncio.run(main())

