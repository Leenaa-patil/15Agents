
from core.categorizer import FileCategorizer
from schemas.analysis_schema import FileAnalysis


def create_analysis(category, confidence):
    return FileAnalysis(
        summary="Test document",
        category=category,
        subcategory="Testing",
        keywords=["test"],
        suggested_filename="test_document",
        confidence=confidence,
    )


def test_high_confidence_classification():
    categorizer = FileCategorizer()

    analysis = create_analysis("Academic", 0.95)

    result = categorizer.categorize(analysis)

    assert result.destination_folder == "Academic"
    assert result.requires_review is False


def test_low_confidence_classification():
    categorizer = FileCategorizer()

    analysis = create_analysis("Finance", 0.40)

    result = categorizer.categorize(analysis)

    assert result.destination_folder == "Needs_Review"
    assert result.requires_review is True


def test_confidence_at_threshold():
    categorizer = FileCategorizer()

    analysis = create_analysis(
        "Projects",
        FileCategorizer.CONFIDENCE_THRESHOLD,
    )

    result = categorizer.categorize(analysis)

    assert result.destination_folder == "Projects"
    assert result.requires_review is False


def test_other_category():
    categorizer = FileCategorizer()

    analysis = create_analysis("Other", 0.90)

    result = categorizer.categorize(analysis)

    assert result.destination_folder == "Other"
