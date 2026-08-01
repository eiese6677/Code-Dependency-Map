from __future__ import annotations

import ast
from collections import defaultdict


def resolve_module(module: str, modules: dict[str, str]) -> str | None:
    """
    Resolve a dotted module name to a project file.

    Example:
        app.utils.parser
            ↓
        app.utils
            ↓
        app
    """

    candidate = module

    while candidate:
        if candidate in modules:
            return modules[candidate]

        if "." not in candidate:
            break

        candidate = candidate.rsplit(".", 1)[0]

    return None


def from_module(current: str, level: int, module: str | None) -> str:
    """
    Resolve a relative import into an absolute module.

    Example:

        current = app.api.user
        from ..core import auth

        ↓

        app.core
    """

    package = current.rsplit(".", 1)[0] if "." in current else ""

    parts = package.split(".") if package else []

    if level:
        parts = parts[: max(0, len(parts) - level + 1)]

    if module:
        parts.extend(module.split("."))

    return ".".join(filter(None, parts))


class ImportResolver(ast.NodeVisitor):
    def __init__(
        self,
        current_module: str,
        modules: dict[str, str],
        local_defs: dict[str, dict[str, str]],
    ):
        self.current_module = current_module
        self.modules = modules
        self.local_defs = local_defs

        self.imported_defs: dict[str, str] = {}

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            asname = alias.asname or alias.name

            target = resolve_module(alias.name, self.modules)

            if target:
                self.imported_defs[asname] = target

    def visit_ImportFrom(self, node: ast.ImportFrom):
        base = from_module(
            self.current_module,
            node.level,
            node.module,
        )

        base_path = resolve_module(base, self.modules)

        for alias in node.names:

            asname = alias.asname or alias.name

            full = f"{base}.{alias.name}" if base else alias.name

            if full in self.modules:
                self.imported_defs[asname] = self.modules[full]
                continue

            if not base_path:
                continue

            target = self.local_defs.get(base, {}).get(alias.name)

            if target:
                self.imported_defs[asname] = target

            prefix = f"{alias.name}."

            for key, value in self.local_defs.get(base, {}).items():

                if key.startswith(prefix):
                    suffix = key[len(prefix):]

                    self.imported_defs[f"{asname}.{suffix}"] = value


def resolve_imports(
    parsed: dict[str, ast.AST],
    modules: dict[str, str],
    local_defs: dict[str, dict[str, str]],
) -> dict[str, dict[str, str]]:
    """
    Build imported symbol table for every module.

    Returns:

        imported_defs[module_name][symbol]
            -> function id / class id / file path
    """

    imported_defs: dict[str, dict[str, str]] = defaultdict(dict)

    for path, tree in parsed.items():

        current_module = path[:-3].replace("/", ".")

        if current_module.endswith(".__init__"):
            current_module = current_module[:-9]

        resolver = ImportResolver(
            current_module=current_module,
            modules=modules,
            local_defs=local_defs,
        )

        resolver.visit(tree)

        imported_defs[current_module] = resolver.imported_defs

    return imported_defs