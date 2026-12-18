"""
Merging Workspaces
==================


Merging the parts of an opened workspace file into the workspace.
Building blocks are added to the library or replace it, building blocks with
the same name as one in the library are handled as the user chooses, and
graphs are kept assigned only to building blocks that exist.
"""

# How the opened building blocks join the library
ADD = "add"
REPLACE_LIBRARY = "replace_library"

# What to do with an opened building block named like one in the library
REPLACE_EXISTING = "replace"
KEEP_BOTH = "keep_both"
SKIP = "skip"


def conflicting_names(bb_data: list[dict], names: list[str]) -> list[str]:
    """The names, in order, that a building block in the library has."""
    library = {bb["name"] for bb in bb_data or []}
    return [name for name in names if name in library]


def copy_name(name: str, taken: set[str]) -> str:
    """``<name>_2`` (or the next free number) for a second building block
    called ``name``."""
    i = 2
    while f"{name}_{i}" in taken:
        i += 1
    return f"{name}_{i}"


def merge_building_blocks(
    bb_data: list[dict],
    color_data: dict | None,
    opened: list[dict],
    mode: str = ADD,
    conflict: str = REPLACE_EXISTING,
) -> tuple[list[dict], dict, dict[str, str]]:
    """The library and its colors once the opened building blocks join it.

    Args:
        bb_data: The library (the "bbs" store).
        color_data: Colors set by the user (the "bb-colors" store).
        opened: Building blocks from a workspace file, each with the
            "color" it was saved with.
        mode: ADD them to the library or REPLACE_LIBRARY with them.
        conflict: For ADD, what to do with one named like a building block
            in the library: REPLACE_EXISTING it (in its place), KEEP_BOTH
            (the opened one gets a new name) or SKIP it.

    Returns:
        The library, the colors, and the opened building blocks' new names
        (old name -> new name) for KEEP_BOTH, to reassign their vertices.
    """
    opened_colors = {bb["name"]: bb["color"] for bb in opened if bb.get("color")}
    opened = [{k: v for k, v in bb.items() if k != "color"} for bb in opened]

    if mode == REPLACE_LIBRARY:
        return opened, opened_colors, {}

    library = [dict(bb) for bb in bb_data or []]
    colors = dict(color_data or {})
    index = {bb["name"]: i for i, bb in enumerate(library)}
    taken = set(index) | {bb["name"] for bb in opened}
    renames = {}
    for bb in opened:
        name = bb["name"]
        if name in index:
            if conflict == SKIP:
                continue
            if conflict == REPLACE_EXISTING:
                library[index[name]] = bb
                colors.pop(name, None)
                if name in opened_colors:
                    colors[name] = opened_colors[name]
                continue
            new_name = copy_name(name, taken)
            taken.add(new_name)
            renames[name] = new_name
            bb = {**bb, "name": new_name}
        library.append(bb)
        if name in opened_colors:
            colors[bb["name"]] = opened_colors[name]
    return library, colors, renames


def reassign(graph_data: dict, renames: dict[str, str], names: set[str]) -> tuple[dict, int]:
    """The graph with its vertices' building blocks renamed, and vertices
    assigned to a building block not in ``names`` unassigned.

    Returns:
        The graph and the number of vertices unassigned.
    """
    unassigned = 0
    vertices = []
    for vertex in graph_data["vertices"]:
        name = vertex.get("building_block")
        name = renames.get(name, name)
        if name is not None and name not in names:
            name = None
            unassigned += 1
        vertices.append({**vertex, "building_block": name})
    return {**graph_data, "vertices": vertices}, unassigned
