from __future__ import annotations

from dataclasses import dataclass

from .quality import QualityReport, QualityIssue

from ..models import AnalysisResult
from .metrics import ProjectMetrics

@dataclass(slots=True)
class Suggestion:
    target: str
    title: str
    description: str
    priority: str

def generate_suggestions(
    result: AnalysisResult,
    report: QualityReport,
    metrics: ProjectMetrics,
):
# def generate_suggestions(
#     report: QualityReport,
# ) -> list[Suggestion]:

    suggestions: list[Suggestion] = []

    for issue in report.issues:

        suggestion = _create_suggestion(issue)

        if suggestion is not None:
            suggestions.append(suggestion)

    priority_order = {
        "high": 0,
        "medium": 1,
        "low": 2,
    }

    suggestions.sort(
        key=lambda s: (
            priority_order[s.priority],
            s.target,
        )
    )

    return suggestions


def _create_suggestion(
    issue: QualityIssue,
) -> Suggestion | None:

    category = issue.category

    if category == "Circular Dependency":
        return Suggestion(
            target=issue.target,
            title="Break Circular Dependency",
            description=(
                "Extract shared functionality into a separate module "
                "or introduce an interface to remove the dependency cycle."
            ),
            priority="high",
        )

    if category == "God File":
        return Suggestion(
            target=issue.target,
            title="Split Large File",
            description=(
                "This file has grown too large. "
                "Consider dividing it into smaller modules "
                "based on responsibilities."
            ),
            priority="high",
        )

    if category == "God Class":
        return Suggestion(
            target=issue.target,
            title="Split Large Class",
            description=(
                "This class contains many methods. "
                "Consider extracting independent responsibilities "
                "into separate classes."
            ),
            priority="high",
        )

    if category == "High Coupling":
        return Suggestion(
            target=issue.target,
            title="Reduce Dependencies",
            description=(
                "This file depends on many other modules. "
                "Consider dependency inversion or extracting "
                "shared functionality."
            ),
            priority="medium",
        )

    if category == "High Fan-in":
        return Suggestion(
            target=issue.target,
            title="Review Shared Module",
            description=(
                "Many modules depend on this file. "
                "Ensure its API is stable and avoid unnecessary changes."
            ),
            priority="medium",
        )

    if category == "Long Function":
        return Suggestion(
            target=issue.target,
            title="Extract Helper Functions",
            description=(
                "Break this function into smaller reusable functions "
                "to improve readability and maintainability."
            ),
            priority="medium",
        )

    if category == "Deep Dependency":
        return Suggestion(
            target=issue.target,
            title="Simplify Dependencies",
            description=(
                "Reduce dependency depth by separating layers "
                "or introducing clearer module boundaries."
            ),
            priority="medium",
        )

    if category == "Deep Inheritance":
        return Suggestion(
            target=issue.target,
            title="Reduce Inheritance Depth",
            description=(
                "Consider composition instead of inheritance "
                "to simplify the class hierarchy."
            ),
            priority="medium",
        )

    if category == "Unused Function":
        return Suggestion(
            target=issue.target,
            title="Remove Unused Function",
            description=(
                "Delete this function if it is no longer needed "
                "or make it private if it is intended for internal use."
            ),
            priority="low",
        )

    if category == "Isolated File":
        return Suggestion(
            target=issue.target,
            title="Review Isolated File",
            description=(
                "This file has no dependency relationships. "
                "Verify whether it is still required by the project."
            ),
            priority="low",
        )

    return None