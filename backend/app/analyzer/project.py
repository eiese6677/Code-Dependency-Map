from __future__ import annotations

from collections import defaultdict

from .parser import parse_sources
from .symbols import collect_symbols
from .imports import resolve_imports
from .inheritance import collect_inheritance
from .calls import collect_calls
from .dependency import build_dependency_graph
from .graph_builder import build_result
from .utils import normalize_path, IGNORED_PARTS

from .metrics import calculate_metrics
from .quality import analyze_quality
from .suggestions import generate_suggestions

def load_sources(
    files: list[tuple[str, bytes]],
) -> tuple[dict[str, str], str]:
    """
    Uploaded files -> normalized python source files
    """

    sources: dict[str, str] = {}
    project_name = "project"

    for raw_path, content in files:

        path = normalize_path(raw_path)

        parts = path.split("/")

        if len(parts) > 1:
            project_name = parts[0]
            path = "/".join(parts[1:])


        if not path.endswith(".py"):
            continue


        if any(
            part in IGNORED_PARTS
            or part.startswith(".")
            for part in path.split("/")
        ):
            continue


        sources[path] = content.decode(
            "utf-8",
            errors="replace",
        )


    return sources, project_name



def analyze_project(
    files: list[tuple[str, bytes]],
):

    # 1. Load source files
    sources, project_name = load_sources(files)


    # 2. Parse AST
    parsed, metrics = parse_sources(
        sources
    )


    # module name -> file path

    modules = {
        path[:-3].replace("/", "."): path
        for path in sources
    }


    # 3. Collect symbols
    symbols = collect_symbols(
        parsed
    )

    # 4. Resolve imports
    imported_defs = resolve_imports(
        parsed,
        modules,
        symbols.local_defs,
    )


    # 5. Inheritance graph
    inheritance_edges = collect_inheritance(
        symbols.classes,
        symbols.class_bases,
        symbols.local_defs,
        imported_defs,
        modules,
    )


    # 6. Function call graph
    call_edges = collect_calls(
        parsed,
        modules,
        symbols.local_defs,
        imported_defs,
        symbols.functions,
    )


    # 7. File dependency graph
    graph, import_labels = build_dependency_graph(
        parsed,
        modules,
    )

    # 8. Build API result
    result = build_result(
        project_name=project_name,
        sources=sources,
        metrics=metrics,
        graph=graph,
        import_labels=import_labels,
        functions=symbols.functions,
        call_edges=call_edges,
        classes=symbols.classes,
        inheritance_edges=inheritance_edges,
        entry_points=symbols.entry_points,
    )

    metrics = calculate_metrics(result)

    quality = analyze_quality(
        result,
        metrics,
    )

    result.suggestions = generate_suggestions(
        result,
        quality,
        metrics,
    )

    return result