"""
Workspace Files
===============


A workspace file is one .json file holding the parts of the workspace the
user saved, each under its own key, so opening it can tell which
parts it holds::

    {
        "stk_draw_workspace": 1,          # file format version
        "graph": {...},                   # TopologyGraph.to_dict()
        "building_blocks": [              # entries of the "bbs" store, with
            {..., "color": [r, g, b]},    # the color it was shown in
        ],
        "molecule": {...},                # the "mol" store (stk_dict)
    }

Topology graph files saved before workspace files hold just the graph and do not
have a version key.
"""

import json

WORKSPACE_KEY = "stk_draw_workspace"
WORKSPACE_VERSION = 1

# Parts of a workspace: key in the file -> name for messages and buttons
GRAPH = "graph"
BUILDING_BLOCKS = "building_blocks"
MOLECULE = "molecule"
PARTS = {
    GRAPH: "topology graph",
    BUILDING_BLOCKS: "building blocks",
    MOLECULE: "molecule",
}


def workspace_file(
    graph_data: dict | None = None,
    bb_data: list[dict] | None = None,
    colors: dict | None = None,
    mol_data: dict | None = None,
) -> dict:
    """The workspace file holding the given parts (``None`` leaves a part out).

    Args:
        graph_data: The "graph" store.
        bb_data: The building blocks to save, from the "bbs" store.
        colors: Each building block's color as shown (name -> [r, g, b], see
            ``stk_utils.building_blocks.bb_colors``).
        mol_data: The "mol" store.
    """
    workspace = {WORKSPACE_KEY: WORKSPACE_VERSION}
    if graph_data is not None:
        workspace[GRAPH] = graph_data
    if bb_data is not None:
        colors = colors or {}
        workspace[BUILDING_BLOCKS] = [
            {**bb, "color": colors[bb["name"]]} if bb["name"] in colors else bb
            for bb in bb_data
        ]
    if mol_data is not None:
        workspace[MOLECULE] = mol_data
    return workspace


def workspace_parts(data: dict) -> list[str]:
    """The parts in an opened .json file, in PARTS order. A file without the
    version key is a topology graph file from before workspace files."""
    if WORKSPACE_KEY not in data:
        return [GRAPH]
    return [part for part in PARTS if part in data]


def workspace_filename(name: str, parts: list[str]) -> str:
    """``<name>_graph.json`` (or ``_building_blocks``, ``_molecule``) for one
    part, and ``<name>_workspace.json`` for more."""
    suffix = parts[0] if len(parts) == 1 else "workspace"
    return f"{name}_{suffix}.json"


def workspace_noun(parts: list[str]) -> str:
    """What a file with these parts is called in buttons and messages."""
    return PARTS[parts[0]] if len(parts) == 1 else "workspace"


def read_workspace(text: str | bytes) -> dict:
    """The workspace in an opened .json file, with its parts under their keys.
    A topology graph file from before workspace files becomes a workspace
    holding just its graph.

    Raises:
        ValueError: If the file isn't a workspace or topology graph file.
    """
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("Not a workspace or topology graph file")
    if WORKSPACE_KEY not in data:
        if "vertices" not in data:
            raise ValueError("Not a workspace or topology graph file")
        return {WORKSPACE_KEY: WORKSPACE_VERSION, GRAPH: data}
    if not any(part in data for part in PARTS):
        raise ValueError("The file contains no topology graph, building blocks, or molecule")
    return data
