
from tools.collector import (
    normalize_url,
    normalize_title,
    deduplicate_sources,
)

from tools.comparison import build_source_mapping
from tools.schemas import SourceNote, ResearchClaim


def test_url_normalization():

    url1 = "https://www.example.com/article/?utm_source=test"
    url2 = "https://example.com/article"

    assert normalize_url(url1) == normalize_url(url2)

    print("PASS: URL normalization")


def test_title_normalization():

    title1 = "GraphRAG: Applications in Healthcare!"
    title2 = "graphrag applications in healthcare"

    assert normalize_title(title1) == normalize_title(title2)

    print("PASS: Title normalization")


def test_duplicate_detection():

    sources = [
        {
            "title": "GraphRAG in Healthcare",
            "url": "https://www.example.com/article"
        },
        {
            "title": "GraphRAG in Healthcare",
            "url": "https://example.com/another-page"
        },
        {
            "title": "A Different Article",
            "url": "https://example.com/different"
        }
    ]

    unique = deduplicate_sources(sources)

    assert len(unique) == 2

    print("PASS: Duplicate detection")


def test_source_id_mapping():

    note = SourceNote(
        title="Test Research Paper",
        url="https://example.com/paper",
        summary="A test summary",
        key_claims=[
            ResearchClaim(
                claim="GraphRAG supports relational retrieval",
                supporting_evidence="The paper describes graph traversal"
            )
        ],
        author_limitations=[],
        analyst_observations=[],
        evidence_quality="moderate",
        research_relevance="Directly relevant"
    )

    mapping, sources_text = build_source_mapping([note])

    assert "S1" in mapping
    assert mapping["S1"]["title"] == "Test Research Paper"
    assert mapping["S1"]["url"] == "https://example.com/paper"
    assert "SOURCE ID: S1" in sources_text

    print("PASS: Source ID mapping")


if __name__ == "__main__":

    print("\n========== TESTING COMPARISON IMPROVEMENTS ==========\n")

    test_url_normalization()
    test_title_normalization()
    test_duplicate_detection()
    test_source_id_mapping()

    print("\nAll tests passed!")
