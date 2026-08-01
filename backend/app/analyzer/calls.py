from __future__ import annotations

import ast

from ..models import FunctionNode
from .utils import attr_chain, module_name


class CallGraphExtractor(ast.NodeVisitor):
    def __init__(
        self,
        path: str,
        current_module: str,
        modules: dict[str, str],
        local_defs: dict[str, dict[str, str]],
        imported_defs: dict[str, dict[str, str]],
        functions_map: dict[str, FunctionNode],
    ):
        self.path = path
        self.current_module = current_module
        self.modules = modules
        self.local_defs = local_defs
        self.imported_defs = imported_defs
        self.functions_map = functions_map

        self.current_class: str | None = None
        self.current_function_id: str | None = None

        # variable -> class id
        self.local_vars: dict[str, str] = {}

        self.edges: set[tuple[str, str]] = set()


    def visit_ClassDef(self, node: ast.ClassDef):
        previous = self.current_class

        self.current_class = node.name

        self.generic_visit(node)

        self.current_class = previous


    def visit_FunctionDef(self, node: ast.FunctionDef):
        self._visit_function(node)


    def visit_AsyncFunctionDef(
        self,
        node: ast.AsyncFunctionDef,
    ):
        self._visit_function(node)


    def _visit_function(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
    ):
        previous_function = self.current_function_id
        previous_vars = self.local_vars

        self.local_vars = {}

        name = (
            f"{self.current_class}.{node.name}"
            if self.current_class
            else node.name
        )

        self.current_function_id = (
            f"{self.path}::{name}"
        )

        self.generic_visit(node)

        self.current_function_id = previous_function
        self.local_vars = previous_vars



    def visit_Assign(self, node: ast.Assign):

        self.generic_visit(node)

        if not isinstance(node.value, ast.Call):
            return


        class_id = self._resolve_constructor(
            node.value.func
        )

        if not class_id:
            return


        for target in node.targets:

            if isinstance(target, ast.Name):
                self.local_vars[target.id] = class_id



    def visit_Call(self, node: ast.Call):

        self.generic_visit(node)

        if not self.current_function_id:
            return


        target = self._resolve_call(node.func)


        if target and target in self.functions_map:

            self.edges.add(
                (
                    self.current_function_id,
                    target,
                )
            )



    def _resolve_constructor(
        self,
        node: ast.expr,
    ) -> str | None:

        # User()
        if isinstance(node, ast.Name):

            name = node.id

            if name in self.local_defs.get(
                self.current_module,
                {},
            ):
                return self.local_defs[
                    self.current_module
                ][name]


            if name in self.imported_defs.get(
                self.current_module,
                {},
            ):
                return self.imported_defs[
                    self.current_module
                ][name]


        # module.User()
        if isinstance(node, ast.Attribute):

            parts = attr_chain(node)

            if not parts:
                return None


            first = parts[0]

            if first in self.imported_defs.get(
                self.current_module,
                {},
            ):

                imported = self.imported_defs[
                    self.current_module
                ][first]


                for mod, path in self.modules.items():

                    if path == imported:

                        key = ".".join(parts[1:])

                        return self.local_defs.get(
                            mod,
                            {},
                        ).get(key)


        return None



    def _resolve_call(
        self,
        node: ast.expr,
    ) -> str | None:


        # func()
        if isinstance(node, ast.Name):

            name = node.id

            if name in self.local_defs.get(
                self.current_module,
                {},
            ):
                return self.local_defs[
                    self.current_module
                ][name]


            if name in self.imported_defs.get(
                self.current_module,
                {},
            ):
                return self.imported_defs[
                    self.current_module
                ][name]


        # obj.method()
        if isinstance(node, ast.Attribute):

            parts = attr_chain(node)

            if not parts:
                return None


            first = parts[0]


            # self.method()
            if first in ("self", "cls"):

                if self.current_class and len(parts) > 1:

                    return (
                        f"{self.path}::"
                        f"{self.current_class}."
                        f"{parts[1]}"
                    )


            # obj.method()
            if first in self.local_vars:

                class_id = self.local_vars[first]

                if len(parts) > 1:

                    return (
                        f"{class_id}."
                        f"{parts[1]}"
                    )


            # imported.method()
            if first in self.imported_defs.get(
                self.current_module,
                {},
            ):

                imported = self.imported_defs[
                    self.current_module
                ][first]


                if "::" in imported:

                    if len(parts) > 1:

                        return (
                            f"{imported}."
                            f"{parts[1]}"
                        )


        return None



def collect_calls(
    parsed: dict[str, ast.AST],
    modules: dict[str, str],
    local_defs: dict[str, dict[str, str]],
    imported_defs: dict[str, dict[str, str]],
    functions_map: dict[str, FunctionNode],
) -> set[tuple[str, str]]:

    edges: set[tuple[str, str]] = set()


    for path, tree in parsed.items():

        extractor = CallGraphExtractor(
            path=path,
            current_module=module_name(path),
            modules=modules,
            local_defs=local_defs,
            imported_defs=imported_defs,
            functions_map=functions_map,
        )

        extractor.visit(tree)

        edges.update(
            extractor.edges
        )


    return edges