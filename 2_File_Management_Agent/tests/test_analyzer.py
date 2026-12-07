
import json
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from core.analyzer import ContentAnalyzer, ContentAnalyzerError


@pytest.fixture
def mock_client():
    """Create a fake Groq client."""
    return MagicMock()


@pytest.fixture
def analyzer(mock_client):
    """Create an analyzer with the fake client."""
    return ContentAnalyzer(client=mock_client)


def make_response(content):
    """Create a response similar to Groq's response structure."""
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=content)
            )
        ]
    )


def valid_analysis():
    """Return a valid AI analysis payload."""
    return {
        "summary": "A document about Python programming.",
        "category": "Academic",
        "subcategory": "Programming",
        "keywords": ["python", "programming", "coding"],
        "suggested_filename": "python_programming_notes",
        "confidence": 0.95,
    }


def test_empty_content_rejected(analyzer, mock_client):
    with pytest.raises(ContentAnalyzerError):
        analyzer.analyze("")

    mock_client.chat.completions.create.assert_not_called()


def test_whitespace_content_rejected(analyzer, mock_client):
    with pytest.raises(ContentAnalyzerError):
        analyzer.analyze("   ")

    mock_client.chat.completions.create.assert_not_called()


def test_successful_analysis(analyzer, mock_client):
    payload = valid_analysis()

    mock_client.chat.completions.create.return_value = (
        make_response(json.dumps(payload))
    )

    result = analyzer.analyze("Python programming notes")

    assert result.category == "Academic"
    assert result.summary == payload["summary"]
    assert result.confidence == 0.95
    assert result.suggested_filename == "python_programming_notes"

    mock_client.chat.completions.create.assert_called_once()


def test_invalid_json_response(analyzer, mock_client):
    mock_client.chat.completions.create.return_value = (
        make_response("{invalid json")
    )

    with pytest.raises(ContentAnalyzerError):
        analyzer.analyze("Some document content")


def test_missing_response_content(analyzer, mock_client):
    mock_client.chat.completions.create.return_value = (
        make_response(None)
    )

    with pytest.raises(
        ContentAnalyzerError,
        match="empty response",
    ):
        analyzer.analyze("Some document content")


def test_invalid_category_rejected(analyzer, mock_client):
    payload = valid_analysis()
    payload["category"] = "Gaming"

    mock_client.chat.completions.create.return_value = (
        make_response(json.dumps(payload))
    )

    with pytest.raises(ContentAnalyzerError):
        analyzer.analyze("Gaming document")


def test_invalid_confidence_rejected(analyzer, mock_client):
    payload = valid_analysis()
    payload["confidence"] = 1.5

    mock_client.chat.completions.create.return_value = (
        make_response(json.dumps(payload))
    )

    with pytest.raises(ContentAnalyzerError):
        analyzer.analyze("Some document content")


def test_groq_api_failure(analyzer, mock_client):
    mock_client.chat.completions.create.side_effect = (
        RuntimeError("Simulated API failure")
    )

    with pytest.raises(
        ContentAnalyzerError,
        match="AI analysis failed",
    ):
        analyzer.analyze("Some document content")


def test_content_length_is_limited(analyzer, mock_client):
    from config import MAX_CONTENT_LENGTH

    payload = valid_analysis()

    mock_client.chat.completions.create.return_value = (
        make_response(json.dumps(payload))
    )

    content = "A" * (MAX_CONTENT_LENGTH + 1000)

    analyzer.analyze(content)

    call_arguments = (
        mock_client.chat.completions.create.call_args
    )

    messages = call_arguments.kwargs["messages"]
    submitted_content = messages[1]["content"]

    assert len(submitted_content.split("<document>\n")[1].split("\n</document>")[0]) == MAX_CONTENT_LENGTH
