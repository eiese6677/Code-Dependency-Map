from __future__ import annotations

import ast

from ..models import ClassNode, InheritanceEdge


def _get_attr_chain(node: ast.AST) -> list[str] | None:
    """
    Convert:

        parent.BaseClass

    into:

        ["parent", "BaseClass"]
    """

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


def _resolve_base_class(
    base: ast.expr,
    current_module: str,
    local_defs: dict[str, dict[str, str]],
    imported_defs: dict[str, dict[str, str]],
    modules: dict[str, str],
) -> str | None:

    # class A(B)
    if isinstance(base, ast.Name):
        name = base.id

        if name in local_defs.get(current_module, {}):
            return local_defs[current_module][name]

        if name in imported_defs.get(current_module, {}):
            return imported_defs[current_module][name]


    # class A(module.B)
    elif isinstance(base, ast.Attribute):

        parts = _get_attr_chain(base)

        if not parts:
            return None

        first = parts[0]

        if first in imported_defs.get(current_module, {}):

            imported = imported_defs[current_module][first]


            # from x import B
            if "::" in imported:
                if len(parts) > 1:
                    return f"{imported}.{parts[1]}"

                return imported


            # import module
            for module_name, path in modules.items():

                if path == imported:

                    key = ".".join(parts[1:])

                    if key in local_defs.get(module_name, {}):
                        return local_defs[module_name][key]

                    break


        elif first in local_defs.get(current_module, {}):

            entity = local_defs[current_module][first]

            if len(parts) > 1:
                return f"{entity}.{parts[1]}"

            return entity


    return None



def collect_inheritance(
    classes: dict[str, ClassNode],
    class_bases: dict[str, list[ast.expr]],
    local_defs: dict[str, dict[str, str]],
    imported_defs: dict[str, dict[str, str]],
    modules: dict[str, str],
) -> list[InheritanceEdge]:

    edges: list[InheritanceEdge] = []


    for class_id, bases in class_bases.items():

        cls = classes[class_id]

        current_module = (
            cls.file[:-3]
            .replace("/", ".")
        )

        if current_module.endswith(".__init__"):
            current_module = current_module[:-9]


        resolved = []


        for base in bases:

            parent_id = _resolve_base_class(
                base,
                current_module,
                local_defs,
                imported_defs,
                modules,
            )


            if parent_id and parent_id in classes:

                resolved.append(parent_id)

                edges.append(
                    InheritanceEdge(
                        source=class_id,
                        target=parent_id,
                    )
                )


        cls.bases = resolved


    return edges