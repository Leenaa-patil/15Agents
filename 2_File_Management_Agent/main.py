
from dataclasses import dataclass
from pathlib import Path

from core.logging_config import configure_logging
from core.reader import FileReader, FileReaderError
from core.analyzer import ContentAnalyzer, ContentAnalyzerError
from core.categorizer import FileCategorizer
from core.organizer import FileOrganizer, FileOrganizerError


# Project directories
BASE_DIR = Path(__file__).resolve().parent

INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"
LOG_DIR = BASE_DIR / "logs"


@dataclass
class ProcessingPlan:
    """Store the planned organization of one file."""

    source: Path
    category: str
    filename: str
    destination: str


class FileManagementAgent:
    """Coordinate file reading, analysis, classification and organization."""

    def __init__(self):
        """Initialize all components and application logging."""

        # Initialize core components.
        self.reader = FileReader()
        self.analyzer = ContentAnalyzer()
        self.categorizer = FileCategorizer()

        self.organizer = FileOrganizer(
            output_directory=OUTPUT_DIR,
            log_directory=LOG_DIR,
        )

        # Ensure required directories exist.
        INPUT_DIR.mkdir(parents=True, exist_ok=True)
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        LOG_DIR.mkdir(parents=True, exist_ok=True)

        # Initialize application logger.
        self.logger = configure_logging(LOG_DIR)

        self.logger.info(
            "File Management Agent initialized."
        )

    def discover_files(self) -> list[Path]:
        """Find supported files in the input directory."""

        supported_extensions = self.reader.SUPPORTED_EXTENSIONS

        files = [
            path
            for path in INPUT_DIR.iterdir()
            if path.is_file()
            and path.suffix.lower() in supported_extensions
        ]

        self.logger.info(
            "Discovered %d supported file(s).",
            len(files),
        )

        return sorted(files)

    def create_processing_plan(
        self,
        files: list[Path],
    ) -> tuple[list[ProcessingPlan], list[str]]:
        """Analyze files and prepare organization previews."""

        plans = []
        failures = []

        print("\n========== ANALYZING FILES ==========\n")

        for index, file_path in enumerate(files, start=1):

            print(
                f"[{index}/{len(files)}] Processing: {file_path.name}"
            )

            self.logger.info(
                "Processing file: %s",
                file_path.name,
            )

            try:
                # Step 1: Extract document content.
                file_data = self.reader.read_file(file_path)

                print("  [OK] File content extracted")

                self.logger.info(
                    "File content extracted: %s",
                    file_path.name,
                )

                # Step 2: Analyze document using AI.
                analysis = self.analyzer.analyze(
                    file_data.content
                )

                print("  [OK] AI analysis completed")

                self.logger.info(
                    "AI analysis completed: %s",
                    file_path.name,
                )

                # Step 3: Determine destination category.
                decision = self.categorizer.categorize(
                    analysis
                )

                print(
                    f"  [OK] Category: {decision.destination_folder}"
                )

                self.logger.info(
                    "File classified: %s -> %s",
                    file_path.name,
                    decision.destination_folder,
                )

                if decision.requires_review:
                    print(
                        "  [REVIEW] Low confidence classification"
                    )

                    self.logger.warning(
                        "Low-confidence classification: %s",
                        file_path.name,
                    )

                # Step 4: Generate a dry-run preview.
                preview = self.organizer.organize_file(
                    source_path=file_path,
                    category=decision.destination_folder,
                    filename=analysis.suggested_filename,
                    dry_run=True,
                )

                plans.append(
                    ProcessingPlan(
                        source=file_path,
                        category=decision.destination_folder,
                        filename=analysis.suggested_filename,
                        destination=preview["destination"],
                    )
                )

                print(
                    "  [OK] Organization preview generated\n"
                )

                self.logger.info(
                    "Organization preview generated: %s -> %s",
                    file_path.name,
                    preview["destination"],
                )

            except (
                FileReaderError,
                ContentAnalyzerError,
                FileOrganizerError,
            ) as error:

                message = f"{file_path.name}: {error}"
                failures.append(message)

                print(f"  [FAILED] {error}\n")

                self.logger.exception(
                    "File processing failed: %s",
                    file_path.name,
                )

            except Exception as error:

                message = (
                    f"{file_path.name}: Unexpected error: {error}"
                )

                failures.append(message)

                print(
                    f"  [FAILED] Unexpected error: {error}\n"
                )

                self.logger.exception(
                    "Unexpected processing error: %s",
                    file_path.name,
                )

        return plans, failures

    @staticmethod
    def display_preview(
        plans: list[ProcessingPlan],
    ) -> None:
        """Display the planned file organization."""

        print("\n========== ORGANIZATION PREVIEW ==========\n")

        if not plans:
            print("No files are ready for organization.")
            return

        for index, plan in enumerate(plans, start=1):

            print(f"{index}. {plan.source.name}")
            print(f"   Category: {plan.category}")
            print(f"   Destination: {plan.destination}\n")

    def execute_plan(
        self,
        plans: list[ProcessingPlan],
    ) -> tuple[int, list[str]]:
        """Execute approved file organization operations."""

        successful = 0
        failures = []

        if not plans:
            return successful, failures

        self.logger.info(
            "Awaiting user approval for %d file(s).",
            len(plans),
        )

        confirmation = input(
            "\nProceed with organizing these files? (yes/no): "
        ).strip().lower()

        if confirmation not in {"yes", "y"}:

            print(
                "\nOperation cancelled. No files were organized."
            )

            self.logger.warning(
                "User cancelled file organization."
            )

            return successful, failures

        print("\n========== ORGANIZING FILES ==========\n")

        self.logger.info(
            "User approved organization of %d file(s).",
            len(plans),
        )

        for plan in plans:

            try:
                result = self.organizer.organize_file(
                    source_path=plan.source,
                    category=plan.category,
                    filename=plan.filename,
                    dry_run=False,
                )

                if result["status"] == "success":

                    successful += 1

                    print(
                        f"[SUCCESS] {plan.source.name}"
                    )

                    self.logger.info(
                        "File organized successfully: %s -> %s",
                        plan.source,
                        result["destination"],
                    )

            except Exception as error:

                message = f"{plan.source.name}: {error}"
                failures.append(message)

                print(f"[FAILED] {message}")

                self.logger.exception(
                    "Organization failed: %s",
                    plan.source.name,
                )

        return successful, failures

    def run(self) -> None:
        """Run the complete file management workflow."""

        print("\n========================================")
        print("       AI FILE MANAGEMENT AGENT")
        print("========================================")

        self.logger.info(
            "File Management Agent execution started."
        )

        files = self.discover_files()

        if not files:

            print(
                "\nNo supported files found in the input folder."
            )

            print(f"Place your files here: {INPUT_DIR}")

            self.logger.warning(
                "No supported files found in input directory."
            )

            return

        print(
            f"\nFound {len(files)} supported file(s)."
        )

        # Analyze files and prepare previews.
        plans, analysis_failures = self.create_processing_plan(
            files
        )

        # Show the user what will happen.
        self.display_preview(plans)

        # Execute only after explicit approval.
        successful, organization_failures = self.execute_plan(
            plans
        )

        all_failures = (
            analysis_failures + organization_failures
        )

        # Final report.
        print("\n========== FINAL REPORT ==========\n")

        print(f"Files discovered: {len(files)}")
        print(f"Files ready: {len(plans)}")
        print(f"Files organized: {successful}")
        print(f"Files failed: {len(all_failures)}")

        self.logger.info(
            "Execution summary: discovered=%d, ready=%d, "
            "organized=%d, failed=%d",
            len(files),
            len(plans),
            successful,
            len(all_failures),
        )

        if (
            len(plans) > 0
            and successful == 0
            and not organization_failures
        ):

            print("\nNo files were organized.")

        if all_failures:

            print("\nFailure details:")

            for failure in all_failures:
                print(f"- {failure}")

        print("\n========================================")
        print("       PROCESSING COMPLETED")
        print("========================================")

        self.logger.info(
            "File Management Agent execution completed."
        )


def main():
    """Application entry point."""

    try:
        agent = FileManagementAgent()
        agent.run()

    except KeyboardInterrupt:

        print("\nOperation interrupted by user.")

    except Exception as error:

        print(f"\nApplication failed: {error}")

        # Log unexpected application-level failures.
        import logging

        logging.getLogger(
            "file_management_agent"
        ).exception(
            "Application terminated unexpectedly."
        )


if __name__ == "__main__":
    main()
