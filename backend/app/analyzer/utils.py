from __future__ import annotations

from pathlib import PurePosixPath


IGNORED_PARTS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".tox",
    ".mypy_cache",
    ".pytest_cache",
}


def normalize_path(path: str) -> str:
    """
    Normalize file paths to project-relative POSIX paths.

    Example:
        .\\src\\main.py
            ↓
        src/main.py
    """

    clean = path.replace("\\", "/").lstrip("/")

    parts = [
        part
        for part in PurePosixPath(clean).parts
        if part not in ("", ".")
    ]

    return "/".join(parts)


def module_name(path: str) -> str:
    """
    Convert a python file path to a module name.

    Example:
        app/utils/parser.py
            ↓
        app.utils.parser

        app/core/__init__.py
            ↓
        app.core
    """

    module = path[:-3].replace("/", ".")

    if module.endswith(".__init__"):
        module = module[:-9]

    return module


def resolve_module(
    module: str,
    modules: dict[str, str],
) -> str | None:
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


def resolve_relative_import(
    current_module: str,
    level: int,
    module: str | None,
) -> str:
    """
    Resolve a relative import.

    Example:

        current = app.api.user
        from ..core import auth

            ↓

        app.core
    """

    package = (
        current_module.rsplit(".", 1)[0]
        if "." in current_module
        else ""
    )

    parts = package.split(".") if package else []

    if level:
        parts = parts[: max(0, len(parts) - level + 1)]

    if module:
        parts.extend(module.split("."))

    return ".".join(filter(None, parts))


def attr_chain(node) -> list[str] | None:
    """
    Convert an Attribute node into a dotted path.

    Example:

        self.db.save

            ↓

        ["self", "db", "save"]
    """

    try:
        import ast
    except ImportError:
        return None

    parts = []

    current = node

    while isinstance(current, ast.Attribute):
        parts.append(current.attr)
        current = current.value

    if isinstance(current, ast.Name):
        parts.append(current.id)
        parts.reverse()
        return parts

    return None

def from_module(current: str, level: int, module: str | None) -> str:
    package = current.rsplit(".", 1)[0] if "." in current else ""
    parts = package.split(".") if package else []
    if level:
        parts = parts[: max(0, len(parts) - level + 1)]
    if module:
        parts.extend(module.split("."))
    return ".".join(filter(None, parts))
