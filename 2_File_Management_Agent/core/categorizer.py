
from schemas.analysis_schema import FileAnalysis
from schemas.category_schema import CategoryDecision


class FileCategorizer:
    """Convert AI analysis into a safe folder decision."""

    CONFIDENCE_THRESHOLD = 0.65

    CATEGORY_FOLDERS = {
        "Academic": "Academic",
        "Finance": "Finance",
        "Professional": "Professional",
        "Projects": "Projects",
        "Personal": "Personal",
        "Other": "Other",
    }

    def categorize(
        self,
        analysis: FileAnalysis,
    ) -> CategoryDecision:
        """Determine the destination folder for a file."""

        if analysis.confidence < self.CONFIDENCE_THRESHOLD:
            return CategoryDecision(
                category=analysis.category,
                subcategory=analysis.subcategory,
                destination_folder="Needs_Review",
                requires_review=True,
                reason="Classification confidence is below threshold.",
            )

        destination = self.CATEGORY_FOLDERS[
            analysis.category
        ]

        return CategoryDecision(
            category=analysis.category,
            subcategory=analysis.subcategory,
            destination_folder=destination,
            requires_review=False,
            reason="Document classification accepted.",
        )
