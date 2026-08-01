from __future__ import annotations

import ast
from collections import defaultdict

import networkx as nx

from .utils import module_name, resolve_module, resolve_relative_import


def build_dependency_graph(
    parsed: dict[str, ast.AST],
    modules: dict[str, str],
) -> tuple[nx.DiGraph, dict[tuple[str, str], set[str]]]:
    """
    Build the file dependency graph.
    """

    graph = nx.DiGraph()
    graph.add_nodes_from(parsed.keys())

    import_labels: dict[tuple[str, str], set[str]] = defaultdict(set)

    for path, tree in parsed.items():
        current = module_name(path)

        for node in ast.walk(tree):

            candidates: list[tuple[str, str]] = []

            if isinstance(node, ast.Import):
                candidates.extend(
                    (alias.name, alias.name)
                    for alias in node.names
                )

            elif isinstance(node, ast.ImportFrom):

                base = resolve_relative_import(
                    current,
                    node.level,
                    node.module,
                )

                for alias in node.names:

                    full = (
                        f"{base}.{alias.name}"
                        if base
                        else alias.name
                    )

                    candidates.append(
                        (
                            full,
                            f"from {base or '.'} import {alias.name}",
                        )
                    )

                if base:
                    candidates.append(
                        (
                            base,
                            f"from {base} import …",
                        )
                    )

            for module, label in candidates:

                target = resolve_module(
                    module,
                    modules,
                )

                if target and target != path:

                    graph.add_edge(
                        path,
                        target,
                    )

                    import_labels[(path, target)].add(label)

    return graph, import_labels