
from tools.schemas import SourceNote, ResearchClaim
from tools.comparison import build_source_mapping


def create_note(title, context, quality="moderate"):

    return SourceNote(
        title=title,
        url="https://example.com",
        summary="Test research article",
        key_claims=[
            ResearchClaim(
                claim="GNNs can support medical diagnosis",
                supporting_evidence="Experimental evaluation reported"
            )
        ],
        author_limitations=[],
        analyst_observations=[],
        evidence_quality=quality,
        research_relevance="Relevant to medical diagnosis",
        study_context=context
    )


def test_study_context_is_preserved():

    note = create_note(
        "Study A",
        "Dataset: ADNI. Task: Alzheimer's classification."
    )

    mapping, text = build_source_mapping([note])

    assert "Dataset: ADNI" in text
    assert "Alzheimer's classification" in text

    print("PASS: Study context preserved")


def test_different_tasks_are_visible():

    notes = [
        create_note(
            "Study A",
            "Task: Alzheimer's classification. Dataset: ADNI."
        ),
        create_note(
            "Study B",
            "Task: Colon image classification. Dataset: Kvasir."
        )
    ]

    mapping, text = build_source_mapping(notes)

    assert "Alzheimer's classification" in text
    assert "Colon image classification" in text

    print("PASS: Different research contexts preserved")


def test_missing_context_is_handled():

    note = create_note(
        "Study C",
        "Not clearly specified"
    )

    mapping, text = build_source_mapping([note])

    assert "Not clearly specified" in text

    print("PASS: Missing context handled")


if __name__ == "__main__":

    test_study_context_is_preserved()
    test_different_tasks_are_visible()
    test_missing_context_is_handled()

    print("\nAll research quality tests passed!")
