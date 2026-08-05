from __future__ import annotations

from dataclasses import dataclass

import networkx as nx

from ..models import AnalysisResult
from ..models import FunctionNode, ClassNode

from collections import defaultdict

import networkx as nx

@dataclass(slots=True)
class ProjectMetrics:
    total_files: int
    total_classes: int
    total_functions: int

    total_loc: int
    average_loc: float

    average_function_length: float

    largest_file: str | None
    largest_class: str | None
    longest_function: str | None

    fan_in: dict[str, int]
    fan_out: dict[str, int]

    function_call_count: dict[str, int]
    function_called_by: dict[str, int]

    inheritance_depth: dict[str, int]

    isolated_files: list[str]

    dependency_depth: dict[str, int]

    maintainability_score: int

    entry_points: set[str]
    entry_point_count: int

    file_to_functions: dict[str, list[FunctionNode]]
    file_to_classes: dict[str, list[ClassNode]]
    class_to_methods: dict[str, list[FunctionNode]]

def _dag_depths(graph: nx.DiGraph) -> dict[str, int]:
    """
    Return longest dependency depth for every node.

    Cycles are collapsed into one SCC before computing depths.
    """

    if not graph.nodes:
        return {}

    # SCC -> DAG
    dag = nx.condensation(graph)

    memo: dict[int, int] = {}

    def dfs(node: int) -> int:
        if node in memo:
            return memo[node]

        children = list(dag.successors(node))

        if not children:
            memo[node] = 0
        else:
            memo[node] = 1 + max(
                dfs(child)
                for child in children
            )

        return memo[node]

    for node in dag.nodes:
        dfs(node)

    depths: dict[str, int] = {}

    for scc_node, members in nx.get_node_attributes(
        dag,
        "members",
    ).items():
        depth = memo[scc_node]

        for original in members:
            depths[original] = depth

    return depths

def calculate_metrics(
    result: AnalysisResult,
) -> ProjectMetrics:

    file_to_functions = defaultdict(list)
    file_to_classes = defaultdict(list)
    class_to_methods = defaultdict(list)

    file_graph = nx.DiGraph()

    file_graph.add_nodes_from(
        node.id for node in result.nodes
    )

    file_graph.add_edges_from(
        (edge.source, edge.target)
        for edge in result.edges
    )

    fan_in = {
        node: file_graph.in_degree(node)
        for node in file_graph.nodes
    }

    fan_out = {
        node: file_graph.out_degree(node)
        for node in file_graph.nodes
    }

    isolated_files = [
        node
        for node in file_graph.nodes
        if fan_in[node] == 0 and fan_out[node] == 0
    ]

    dependency_depth = _dag_depths(file_graph)

    call_graph = nx.DiGraph()

    call_graph.add_nodes_from(
        function.id
        for function in result.functions
    )

    entry_points = set(result.entry_points)

    call_graph.add_edges_from(
        (edge.source, edge.target)
        for edge in result.function_edges
    )

    function_call_count = {
        node: call_graph.out_degree(node)
        for node in call_graph.nodes
    }

    function_called_by = {
        node: call_graph.in_degree(node)
        for node in call_graph.nodes
    }

    inherit_graph = nx.DiGraph()

    inherit_graph.add_nodes_from(
        cls.id
        for cls in result.classes
    )

    inherit_graph.add_edges_from(
        (edge.source, edge.target)
        for edge in result.inheritance_edges
    )

    inheritance_depth = _dag_depths(
        inherit_graph
    )

    total_loc = sum(
        node.metrics.lines
        for node in result.nodes
    )

    average_loc = (
        total_loc / len(result.nodes)
        if result.nodes
        else 0
    )

    average_function_length = (
        sum(f.length for f in result.functions)
        / len(result.functions)
        if result.functions
        else 0
    )

    largest_file = None

    if result.nodes:
        largest_file = max(
            result.nodes,
            key=lambda n: n.metrics.lines,
        ).id

    largest_class = None

    if result.classes:
        # largest_class = max(
        #     result.classes,
        #     key=lambda c: c.methods,
        # ).id
        largest_class = max(
            result.classes,
            key=lambda c: len(c.method_ids),
        ).id

    longest_function = None

    if result.functions:
        longest_function = max(
            result.functions,
            key=lambda f: f.length,
        ).id

    score = 100

    score -= len(result.cycles) * 5

    score -= sum(
        fan > 10
        for fan in fan_out.values()
    ) * 2

    score -= sum(
        depth > 5
        for depth in dependency_depth.values()
    ) * 2

    score -= sum(
        f.length > 80
        for f in result.functions
    ) * 2

    score = max(0, score)

    for function in result.functions:
        file_to_functions[function.file].append(function)

        if function.class_name:
            class_to_methods[
                f"{function.file}::{function.class_name}"
            ].append(function)

    for cls in result.classes:
        file_to_classes[cls.file].append(cls)

    return ProjectMetrics(
        total_files=len(result.nodes),
        total_classes=len(result.classes),
        total_functions=len(result.functions),

        total_loc=total_loc,
        average_loc=average_loc,

        average_function_length=average_function_length,

        largest_file=largest_file,
        largest_class=largest_class,
        longest_function=longest_function,

        fan_in=fan_in,
        fan_out=fan_out,

        function_call_count=function_call_count,
        function_called_by=function_called_by,

        inheritance_depth=inheritance_depth,

        isolated_files=isolated_files,

        dependency_depth=dependency_depth,

        maintainability_score=score,

        file_to_functions=file_to_functions,
        file_to_classes=file_to_classes,
        class_to_methods=class_to_methods,
        entry_points=entry_points,
        entry_point_count=len(entry_points),
    )