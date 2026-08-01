from __future__ import annotations

import ast
from collections import defaultdict
from dataclasses import dataclass

from ..models import ClassNode, FunctionNode


@dataclass(slots=True)
class SymbolTable:
    functions: dict[str, FunctionNode]
    classes: dict[str, ClassNode]
    local_defs: dict[str, dict[str, str]]
    class_bases: dict[str, list[ast.expr]]


class SymbolCollector(ast.NodeVisitor):
    def __init__(self, path: str):
        self.path = path
        self.module = self._module_name(path)

        self.functions: dict[str, FunctionNode] = {}
        self.classes: dict[str, ClassNode] = {}
        self.local_defs: dict[str, str] = {}
        self.class_bases: dict[str, list[ast.expr]] = {}

        self.current_class: str | None = None

    @staticmethod
    def _module_name(path: str) -> str:
        value = path[:-3].replace("/", ".")
        if value.endswith(".__init__"):
            value = value[:-9]
        return value

    def visit_ClassDef(self, node: ast.ClassDef):
        class_id = f"{self.path}::{node.name}"

        self.classes[class_id] = ClassNode(
            id=class_id,
            name=node.name,
            file=self.path,
            bases=[],
        )

        self.class_bases[class_id] = node.bases
        self.local_defs[node.name] = class_id

        previous = self.current_class
        self.current_class = node.name

        for child in node.body:
            self.visit(child)

        self.current_class = previous

    def visit_FunctionDef(self, node: ast.FunctionDef):
        self._add_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self._add_function(node)

    def _add_function(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
    ):
        lineno = node.lineno
        end_lineno = getattr(node, "end_lineno", lineno)

        if self.current_class:
            display_name = f"{self.current_class}.{node.name}"
            func_id = f"{self.path}::{display_name}"

            self.local_defs[display_name] = func_id

            self.functions[func_id] = FunctionNode(
                id=func_id,
                name=display_name,
                file=self.path,
                class_name=self.current_class,
                lineno=lineno,
                end_lineno=end_lineno,
            )
        else:
            func_id = f"{self.path}::{node.name}"

            self.local_defs[node.name] = func_id

            self.functions[func_id] = FunctionNode(
                id=func_id,
                name=node.name,
                file=self.path,
                lineno=lineno,
                end_lineno=end_lineno,
            )


def collect_symbols(
    parsed: dict[str, ast.AST],
) -> SymbolTable:
    """
    Collect all classes, functions and methods defined in the project.
    """

    functions: dict[str, FunctionNode] = {}
    classes: dict[str, ClassNode] = {}
    class_bases: dict[str, list[ast.expr]] = {}

    local_defs: dict[str, dict[str, str]] = defaultdict(dict)

    for path, tree in parsed.items():
        collector = SymbolCollector(path)
        collector.visit(tree)

        functions.update(collector.functions)
        classes.update(collector.classes)
        class_bases.update(collector.class_bases)

        local_defs[collector.module] = collector.local_defs

    return SymbolTable(
        functions=functions,
        classes=classes,
        local_defs=local_defs,
        class_bases=class_bases,
    )