
from pathlib import Path

import main as app
from schemas.analysis_schema import FileAnalysis


class FakeAnalyzer:
    """Simulate a successful AI analysis without an API call."""

    def analyze(self, content: str) -> FileAnalysis:
        return FileAnalysis(
            summary="Python programming notes",
            category="Academic",
            subcategory="Programming",
            keywords=["python", "programming"],
            suggested_filename="python_programming_notes",
            confidence=0.96,
        )


def setup_test_environment(tmp_path, monkeypatch):
    """Create isolated input, output and log directories."""

    input_dir = tmp_path / "input"
    output_dir = tmp_path / "output"
    log_dir = tmp_path / "logs"

    input_dir.mkdir()

    monkeypatch.setattr(app, "INPUT_DIR", input_dir)
    monkeypatch.setattr(app, "OUTPUT_DIR", output_dir)
    monkeypatch.setattr(app, "LOG_DIR", log_dir)

    monkeypatch.setattr(
        app,
        "ContentAnalyzer",
        FakeAnalyzer,
    )

    return input_dir, output_dir, log_dir


def test_no_files_found(tmp_path, monkeypatch, capsys):
    """The application should handle an empty input directory."""

    input_dir, _, _ = setup_test_environment(
        tmp_path,
        monkeypatch,
    )

    agent = app.FileManagementAgent()
    agent.run()

    captured = capsys.readouterr()

    assert "No supported files found" in captured.out
    assert list(input_dir.iterdir()) == []


def test_user_cancels_organization(
    tmp_path,
    monkeypatch,
    capsys,
):
    """Declining confirmation must leave the source untouched."""

    input_dir, output_dir, _ = setup_test_environment(
        tmp_path,
        monkeypatch,
    )

    source = input_dir / "python_notes.txt"
    source.write_text(
        "Python is a programming language.",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        "builtins.input",
        lambda _: "no",
    )

    agent = app.FileManagementAgent()
    agent.run()

    captured = capsys.readouterr()

    assert "Operation cancelled" in captured.out
    assert source.exists()
    assert not (
        output_dir / "Academic" / "python_programming_notes.txt"
    ).exists()


def test_successful_end_to_end_workflow(
    tmp_path,
    monkeypatch,
    capsys,
):
    """The application should analyze and organize a file."""

    input_dir, output_dir, log_dir = setup_test_environment(
        tmp_path,
        monkeypatch,
    )

    source = input_dir / "python_notes.txt"
    source.write_text(
        "Python is a high-level programming language.",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        "builtins.input",
        lambda _: "yes",
    )

    agent = app.FileManagementAgent()
    agent.run()

    captured = capsys.readouterr()

    destination = (
        output_dir
        / "Academic"
        / "python_programming_notes.txt"
    )

    assert "[OK] AI analysis completed" in captured.out
    assert "[SUCCESS] python_notes.txt" in captured.out

    assert not source.exists()
    assert destination.exists()

    assert (
        destination.read_text(encoding="utf-8")
        == "Python is a high-level programming language."
    )

    transaction_log = log_dir / "transactions.jsonl"

    assert transaction_log.exists()
    assert '"event": "organize"' in transaction_log.read_text(
        encoding="utf-8"
    )
