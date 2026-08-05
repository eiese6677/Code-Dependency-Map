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
    entry_points: set[str]


class SymbolCollector(ast.NodeVisitor):
    def __init__(self, path: str):
        self.path = path
        self.module = self._module_name(path)

        self.functions: dict[str, FunctionNode] = {}
        self.classes: dict[str, ClassNode] = {}
        self.local_defs: dict[str, str] = {}
        self.class_bases: dict[str, list[ast.expr]] = {}

        self.current_class: str | None = None

        self.entry_points: set[str] = set()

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

    def visit_If(self, node: ast.If):
        if self._is_main_guard(node.test):
            self._collect_entry_calls(node.body)

        self.generic_visit(node)
        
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
                length=end_lineno - lineno + 1,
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
                length=end_lineno - lineno + 1,
            )

        for decorator in node.decorator_list:
            # @app.get(...)
            # @router.post(...)
            if isinstance(decorator, ast.Call):
                target = decorator.func
            else:
                target = decorator

            if isinstance(target, ast.Attribute):

                if target.attr in {
                    "get",
                    "post",
                    "put",
                    "delete",
                    "patch",
                    "options",
                    "head",
                    "websocket",
                }:
                    self.entry_points.add(func_id)

        if node.name.startswith("test_"):
            self.entry_points.add(func_id)

    def _is_main_guard(self, test: ast.expr) -> bool:

        return (
            isinstance(test, ast.Compare)
            and isinstance(test.left, ast.Name)
            and test.left.id == "__name__"
            and len(test.ops) == 1
            and isinstance(test.ops[0], ast.Eq)
            and len(test.comparators) == 1
            and isinstance(test.comparators[0], ast.Constant)
            and test.comparators[0].value == "__main__"
        )


    def _collect_entry_calls(
        self,
        body: list[ast.stmt],
    ):

        class EntryVisitor(ast.NodeVisitor):

            def __init__(self, collector: "SymbolCollector"):
                self.collector = collector

            def visit_Call(self, node: ast.Call):

                func_id = self._resolve(node.func)

                if func_id:
                    self.collector.entry_points.add(func_id)

                self.generic_visit(node)

            def _resolve(
                self,
                node: ast.expr,
            ) -> str | None:

                # main()
                if isinstance(node, ast.Name):
                    return self.collector.local_defs.get(node.id)

                # app.run(), cli.main() 등
                if isinstance(node, ast.Attribute):

                    parts = []

                    while isinstance(node, ast.Attribute):
                        parts.append(node.attr)
                        node = node.value

                    if isinstance(node, ast.Name):
                        parts.append(node.id)

                    parts.reverse()

                    dotted = ".".join(parts)

                    return self.collector.local_defs.get(dotted)

                return None

        visitor = EntryVisitor(self)

        for stmt in body:
            visitor.visit(stmt)

def collect_symbols(
    parsed: dict[str, ast.AST],
) -> SymbolTable:

    functions: dict[str, FunctionNode] = {}
    classes: dict[str, ClassNode] = {}
    class_bases: dict[str, list[ast.expr]] = {}

    local_defs: dict[str, dict[str, str]] = defaultdict(dict)

    entry_points: set[str] = set()

    for path, tree in parsed.items():

        collector = SymbolCollector(path)

        collector.visit(tree)

        functions.update(
            collector.functions
        )

        classes.update(
            collector.classes
        )

        class_bases.update(
            collector.class_bases
        )

        local_defs[collector.module] = (
            collector.local_defs
        )

        entry_points.update(
            collector.entry_points
        )


    return SymbolTable(
        functions=functions,
        classes=classes,
        local_defs=local_defs,
        class_bases=class_bases,
        entry_points=entry_points,
    )