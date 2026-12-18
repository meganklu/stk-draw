"""
Building blocks store data.

The building-blocks store is a list of records shared by every topology graph:

    {"name": str, "mol": mol dict, "active": bool, "source": str}

Names are unique. ``source`` is where the molecule comes from: "editor"
(SMILES or the molecule editor, which rebuild its geometry) or "file" (a
molecule file or a constructed molecule, whose geometry is kept).
Building blocks are assigned to vertices on the graph itself.
Each graph vertex has ``"building_block"``, the name of its building
block (None if unassigned).

Building block colors (for coloring graph vertices by building block) are in
the separate "bb-colors" store (name -> [r, g, b]), and the color of
unassigned vertices in the "bb-unassigned-color" store, so changing a color
does not rebuild the molecule. See bb_colors.

If no vertex is assigned, stk assigns the active building blocks to vertices by
their order in the list. Otherwise every vertex must be assigned, and
building blocks not assigned to any vertex are not used.
"""

import stk

from stk_utils.stk_dict import mol_from_dict
from utils.text import join_words
from settings.config import DEFAULT_PALETTE, UNASSIGNED_COLOR


def bbs_from_data(
    bb_data: list[dict],
    graph_data: dict,
) -> list[stk.BuildingBlock] | dict[stk.BuildingBlock, tuple[int, ...]]:
    """
    Get building blocks in the form a stk topology graph accepts.

    Raises:
        ValueError: If only some vertices are assigned, or a vertex is
            assigned a building block that does not exist or has no atoms.
    """
    assignments = {
        vertex["id"]: vertex.get("building_block")
        for vertex in graph_data["vertices"]
    }

    if not any(assignments.values()):
        # Only use molecules with atoms
        return [mol_from_dict(bb["mol"]) for bb in bb_data if bb["mol"] and bb["active"]]

    unassigned = sorted(i for i, name in assignments.items() if not name)
    if unassigned:
        raise ValueError(
            f"Assign building blocks to vertices {unassigned} "
            "(or remove every assignment)"
        )

    # Building block name -> vertex ids
    vertices = {}
    for vertex_id, name in sorted(assignments.items()):
        vertices.setdefault(name, []).append(vertex_id)

    bbs = {bb["name"]: bb for bb in bb_data}
    missing = [name for name in vertices if name not in bbs]
    if missing:
        raise ValueError(
            f"Vertices are assigned to building blocks that do not exist: "
            f"{join_words(missing)}"
        )
    empty = [name for name in vertices if not bbs[name]["mol"]]
    if empty:
        raise ValueError(
            f"Add atoms to building blocks assigned to vertices: "
            f"{join_words(empty)}"
        )

    return {
        mol_from_dict(bbs[name]["mol"]): tuple(ids)
        for name, ids in vertices.items()
    }


def used_bb_names(bb_data: list[dict], graph_data: dict) -> list[str]:
    """
    Names of the building blocks a molecule built from this graph uses, in
    library order (see bbs_from_data): the building blocks assigned to
    vertices, or the active ones with atoms when no vertex is assigned.
    """
    assigned = {
        vertex.get("building_block") for vertex in graph_data["vertices"]
    } - {None}
    return [
        bb["name"]
        for bb in bb_data or []
        if (bb["name"] in assigned if assigned else bb["mol"] and bb["active"])
    ]


def bb_index_from_name(bb_data, name):
    """Return the building block's index as a "bb-selected" value, or "" if not found."""
    return next(
        (str(i) for i, bb in enumerate(bb_data) if bb["name"] == name),
        "",
    )


SOURCE_EDITOR = "editor"
SOURCE_FILE = "file"


def bb_source(bb: dict) -> str:
    """Where the building block's molecule comes from ("editor" or "file")."""
    return bb.get("source") or SOURCE_EDITOR


def unique_bb_name(bb_data: list[dict], base: str = "bb") -> str:
    """
    Get a building block name not already used in bb_data.
    """
    names = {bb["name"] for bb in bb_data}
    i = 1
    while f"{base}{i}" in names:
        i += 1
    return f"{base}{i}"


def bb_colors(
    bb_data: list[dict],
    color_data: dict | None,
    unassigned_color: list[int] | None = None,
) -> dict[str | None, list[int]]:
    """
    Get the color of each building block (name -> [r, g, b]), and of
    unassigned vertices under the key None (a vertex's "building_block" when
    it is unassigned).

    Colors set by the user are in the "bb-colors" store (name -> color) and the
    "bb-unassigned-color" store. Building blocks without one use the default
    palette from the bottom up by their position in the list, and unassigned
    vertices UNASSIGNED_COLOR.
    """
    color_data = color_data or {}
    colors = {
        bb["name"]: list(
            color_data.get(bb["name"])
            # Bottom to top, to differ from the vertex type colors
            or DEFAULT_PALETTE[::-1][i % len(DEFAULT_PALETTE)]
        )
        for i, bb in enumerate(bb_data or [])
    }
    colors[None] = list(unassigned_color or UNASSIGNED_COLOR)
    return colors
