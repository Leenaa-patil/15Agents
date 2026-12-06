
from tools.schemas import SourceNote, ResearchClaim


VALID_QUALITIES = {
    "strong",
    "moderate",
    "weak",
    "unsupported"
}


def create_note(quality):

    return SourceNote(
        title="Test Research",
        url="https://example.com",
        summary="Test summary",
        key_claims=[
            ResearchClaim(
                claim="Example research claim",
                supporting_evidence="Example supporting evidence"
            )
        ],
        author_limitations=[],
        analyst_observations=[],
        evidence_quality=quality,
        research_relevance="Testing evidence quality"
    )


def test_valid_quality_levels():

    for quality in VALID_QUALITIES:

        note = create_note(quality)

        assert note.evidence_quality == quality

    print("PASS: All four evidence quality levels accepted")


def test_invalid_quality_rejected():

    try:
        create_note("excellent")
    except Exception:
        print("PASS: Invalid quality rejected")
        return

    raise AssertionError("Invalid evidence quality was accepted")


if __name__ == "__main__":

    test_valid_quality_levels()
    test_invalid_quality_rejected()

    print("\nAll evidence quality schema tests passed!")
