from __future__ import annotations

import ast
from dataclasses import dataclass

from ..models import FileMetrics


@dataclass(slots=True)
class ParsedSource:
    path: str
    module: str
    source: str
    tree: ast.AST
    metrics: FileMetrics


def parse_source(
    path: str,
    source: str,
) -> ParsedSource:
    """
    Parse a single Python source file.

    Syntax errors do not stop the analysis.
    Instead, an empty module is returned.
    """

    try:
        tree = ast.parse(
            source,
            filename=path,
        )

    except SyntaxError:
        tree = ast.Module(
            body=[],
            type_ignores=[],
        )

    metrics = FileMetrics(
        lines=len(source.splitlines()),

        functions=sum(
            isinstance(
                node,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                ),
            )
            for node in ast.walk(tree)
        ),

        classes=sum(
            isinstance(
                node,
                ast.ClassDef,
            )
            for node in ast.walk(tree)
        ),

        imports=sum(
            isinstance(
                node,
                (
                    ast.Import,
                    ast.ImportFrom,
                ),
            )
            for node in ast.walk(tree)
        ),
    )

    module = path[:-3].replace("/", ".")

    if module.endswith(".__init__"):
        module = module[:-9]

    return ParsedSource(
        path=path,
        module=module,
        source=source,
        tree=tree,
        metrics=metrics,
    )


def parse_sources(
    sources: dict[str, str],
) -> tuple[
    dict[str, ast.AST],
    dict[str, FileMetrics],
]:
    """
    Parse every source file.

    Returns:
        trees:
            path -> AST tree

        metrics:
            path -> file metrics
    """

    trees: dict[str, ast.AST] = {}
    metrics: dict[str, FileMetrics] = {}

    for path, source in sources.items():

        result = parse_source(
            path,
            source,
        )

        trees[path] = result.tree
        metrics[path] = result.metrics

    return trees, metrics