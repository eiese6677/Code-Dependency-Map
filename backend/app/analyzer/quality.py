from __future__ import annotations

from dataclasses import dataclass

from ..models import AnalysisResult
from .metrics import ProjectMetrics


@dataclass(slots=True)
class QualityIssue:
    category: str
    severity: str
    target: str
    message: str
    evidence: dict[str, object]


@dataclass(slots=True)
class QualityReport:
    issues: list[QualityIssue]

    @property
    def warnings(self) -> int:
        return sum(i.severity == "warning" for i in self.issues)

    @property
    def errors(self) -> int:
        return sum(i.severity == "error" for i in self.issues)


def analyze_quality(
    result: AnalysisResult,
    metrics: ProjectMetrics,
) -> QualityReport:

    issues: list[QualityIssue] = []

    # -------------------------
    # Circular dependency
    # -------------------------

    for cycle in result.cycles:
        issues.append(
            QualityIssue(
                category="Circular Dependency",
                severity="error",
                target=" -> ".join(cycle),
                message="Circular dependency detected.",
                evidence={
                    "cycle": cycle,
                }
            )
        )

    # -------------------------
    # God File
    # -------------------------

    for node in result.nodes:

        m = node.metrics

        if (
            m.lines > 500
            or m.functions > 20
            or m.classes > 8
        ):
            issues.append(
                QualityIssue(
                    category="God File",
                    severity="warning",
                    target=node.id,
                    message=(
                        f"{m.lines} lines, "
                        f"{m.functions} functions, "
                        f"{m.classes} classes."
                    ),
                    evidence={
                        "functions": node.metrics.functions,
                        "classes": node.metrics.classes,
                        "lines": node.metrics.lines,
                    }
                )
            )

    # -------------------------
    # High Fan-out
    # -------------------------

    for file, value in metrics.fan_out.items():

        if value > 10:

            issues.append(
                QualityIssue(
                    category="High Coupling",
                    severity="warning",
                    target=file,
                    message=f"Depends on {value} files.",
                    evidence={
                        "dependencies": node.dependencies,
                    }
                )
            )

    # -------------------------
    # High Fan-in
    # -------------------------

    for file, value in metrics.fan_in.items():

        if value > 10:

            issues.append(
                QualityIssue(
                    category="High Fan-in",
                    severity="warning",
                    target=file,
                    message=f"Referenced by {value} files.",
                    evidence=f"in_degree={value}"
                )
            )

    # -------------------------
    # Dead Function
    # -------------------------

    for function in result.functions:

        if function.id in metrics.entry_points:
            continue

        incoming = metrics.function_called_by.get(
            function.id,
            0,
        )

        if incoming == 0:

            issues.append(
                QualityIssue(
                    category="Unused Function",
                    severity="warning",
                    target=function.id,
                    message="No incoming calls detected.",
                    evidence="called_by=0",
                )
            )

    # -------------------------
    # God Class
    # -------------------------

    for cls in result.classes:

        method_count = len(cls.method_ids)

        if method_count > 20:

            issues.append(
                QualityIssue(
                    category="God Class",
                    severity="warning",
                    target=cls.id,
                    message=f"{method_count} methods.",
                    evidence=f"method_count={method_count}",
                )
            )

    # -------------------------
    # Deep Dependency
    # -------------------------

    for file, depth in metrics.dependency_depth.items():

        if depth >= 6:

            issues.append(
                QualityIssue(
                    category="Deep Dependency",
                    severity="warning",
                    target=file,
                    message=f"Dependency depth = {depth}.",
                    evidence=f"dependency_depth={depth}",
                )
            )

    # -------------------------
    # Deep Inheritance
    # -------------------------

    for cls, depth in metrics.inheritance_depth.items():

        if depth >= 4:

            issues.append(
                QualityIssue(
                    category="Deep Inheritance",
                    severity="warning",
                    target=cls,
                    message=f"Inheritance depth = {depth}.",
                    evidence=f"inheritance_depth={depth}",
                )
            )

    # -------------------------
    # Isolated File
    # -------------------------

    for file in metrics.isolated_files:

        issues.append(
            QualityIssue(
                category="Isolated File",
                severity="warning",
                target=file,
                message="No dependency relationship.",
                evidence="fan_in=0, fan_out=0",
            )
        )

    issues.sort(
        key=lambda issue: (
            issue.severity != "error",
            issue.category,
            issue.target,
        )
    )

    return QualityReport(
        issues=issues,
    )