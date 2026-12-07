
# AI File Management Agent

An AI-powered file management system that automatically reads, analyzes, classifies, renames, and organizes documents using a Large Language Model (LLM).

The agent uses Groq AI for document understanding and Python-based file processing for safe organization.

## Features

- Extracts content from PDF, DOCX, TXT, CSV, and XLSX files.
- Uses an LLM to generate document summaries and keywords.
- Automatically classifies documents into predefined categories.
- Generates descriptive and filesystem-safe filenames.
- Detects filename collisions.
- Provides an organization preview before making changes.
- Requires user approval before organizing files.
- Verifies copied files using SHA-256 hashes.
- Maintains transaction logs.
- Supports rollback of organized files.
- Uses structured logging with automatic log rotation.
- Includes automated unit and integration tests.

## Supported Categories

- Academic
- Finance
- Professional
- Projects
- Personal
- Other
- Needs_Review

Low-confidence AI classifications are sent to `Needs_Review`.

## Project Structure

```text
2_File_Management_Agent/
│
├── main.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
│
├── core/
│   ├── reader.py
│   ├── analyzer.py
│   ├── categorizer.py
│   ├── renamer.py
│   ├── organizer.py
│   └── logging_config.py
│
├── schemas/
│   ├── file_schema.py
│   ├── analysis_schema.py
│   └── category_schema.py
│
├── input/
├── output/
├── logs/
│
└── tests/
    ├── test_reader.py
    ├── test_analyzer.py
    ├── test_categorizer.py
    ├── test_renamer.py
    ├── test_organizer.py
    └── test_main.py
```

## Tech Stack

- Python 3.13
- Groq API
- Pydantic
- Pandas
- PyPDF
- python-docx
- OpenPyXL
- pytest
- python-dotenv

## Installation

Clone the repository:

```bash
git clone <your-repository-url>
cd 2_File_Management_Agent
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Never commit your actual `.env` file or API key.

## Usage

1. Place supported documents inside the `input/` directory.
2. Run the application:

```bash
python main.py
```

3. The agent extracts and analyzes document content.
4. It generates an organization preview.
5. Review the proposed destinations.
6. Approve the operation by entering `yes`.

Organized files are placed inside category-specific directories in `output/`.

## Example Workflow

```text
Input:
    python_notes.txt

AI Analysis:
    Summary: Python programming notes
    Category: Academic
    Keywords: python, programming, coding

Generated Filename:
    python_programming_notes.txt

Output:
    output/
        Academic/
            python_programming_notes.txt
```

## Safety and Reliability

- User approval is required before file organization.
- Original files are preserved until the copied file is verified.
- SHA-256 checksums verify file integrity.
- Filename sanitization prevents unsafe filenames.
- Collision detection avoids overwriting existing files.
- Transaction records support auditing and rollback.
- Low-confidence classifications are flagged for review.

## Logging

Application logs are stored in:

```text
logs/application.log
```

File organization transactions are recorded in:

```text
logs/transactions.jsonl
```

Application logs use rotating file handlers to limit log-file growth.

## Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

The project includes unit tests and integration tests for its core components.

## Current Limitations

- AI analysis requires an active Groq API connection.
- Scanned PDFs without extractable text require OCR support, which is not currently implemented.
- Large documents are truncated to a configured content limit before AI analysis.
- AI-generated classifications may require human review.

## Future Improvements

- OCR support for scanned documents.
- Duplicate document detection.
- Batch processing improvements.
- More advanced classification strategies.
- Shared dashboard integrating multiple AI agents.

