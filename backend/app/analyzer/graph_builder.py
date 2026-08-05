from __future__ import annotations

from pathlib import PurePosixPath

import networkx as nx

from ..models import (
    AnalysisResult,
    AnalysisSummary,
    GraphEdge,
    GraphNode,
    FunctionEdge,
    FunctionNode,
    ClassNode,
    InheritanceEdge,
    FileMetrics,
)


def build_dependency_graph(
    sources: dict[str, str],
    metrics: dict[str, FileMetrics],
    graph: nx.DiGraph,
):
    reverse = graph.reverse(copy=False)

    nodes = [
        GraphNode(
            id=path,
            name=PurePosixPath(path).name,
            path=path,
            module=path[:-3].replace("/", "."),
            metrics=metrics[path],
            dependencies=sorted(graph.successors(path)),
            dependents=sorted(graph.predecessors(path)),
            impact=sorted(nx.descendants(reverse, path)),
        )
        for path in sorted(sources)
    ]

    return nodes


def build_dependency_edges(
    graph: nx.DiGraph,
    import_labels: dict[tuple[str, str], set[str]],
    cycle_edges: set[tuple[str, str]],
):
    return [
        GraphEdge(
            source=source,
            target=target,
            imports=sorted(import_labels[(source, target)]),
            circular=(source, target) in cycle_edges,
        )
        for source, target in sorted(graph.edges)
    ]


def build_cycles(graph: nx.DiGraph):
    raw_cycles = list(nx.simple_cycles(graph))

    cycle_edges: set[tuple[str, str]] = set()

    cycles = []

    for cycle in raw_cycles:
        closed = cycle + [cycle[0]]

        cycles.append(closed)

        cycle_edges.update(zip(closed, closed[1:]))

    return cycles, cycle_edges


def build_result(
    *,
    project_name: str,
    sources: dict[str, str],
    metrics: dict[str, FileMetrics],
    graph: nx.DiGraph,
    import_labels: dict[tuple[str, str], set[str]],
    functions: dict[str, FunctionNode],
    call_edges: set[tuple[str, str]],
    classes: dict[str, ClassNode],
    inheritance_edges: list[InheritanceEdge],
    entry_points: set[str],
) -> AnalysisResult:

    cycles, cycle_edges = build_cycles(graph)

    nodes = build_dependency_graph(
        sources,
        metrics,
        graph,
    )

    edges = build_dependency_edges(
        graph,
        import_labels,
        cycle_edges,
    )

    folders = {
        str(PurePosixPath(path).parent)
        for path in sources
        if "/" in path
    }

    return AnalysisResult(
        summary=AnalysisSummary(
            project_name=project_name,
            files=len(sources),
            edges=len(edges),
            folders=len(folders),
            cycles=len(cycles),
        ),
        nodes=nodes,
        edges=edges,
        cycles=cycles,
        functions=sorted(functions.values(), key=lambda x: x.id),
        function_edges=[
            FunctionEdge(source=s, target=t)
            for s, t in sorted(call_edges)
        ],
        classes=sorted(classes.values(), key=lambda x: x.id),
        inheritance_edges=sorted(
            inheritance_edges,
            key=lambda e: (e.source, e.target),
        ),
        entry_points=sorted(entry_points),
        suggestions=[]
    )