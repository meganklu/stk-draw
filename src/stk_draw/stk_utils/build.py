"""
Molecule Building
=================


Build the stk molecule of a topology graph from its building blocks.
"""

import stk

from stk_utils.building_blocks import bbs_from_data
from topology_types.registry import TOPOLOGY_TYPES


class BuildError(ValueError):
    """The molecule can't be built from the graph and building blocks as
    they are. Shown in a notification with the given color and duration."""

    def __init__(self, message: str, color: str = "danger", duration: int = 6000):
        super().__init__(message)
        self.color = color
        self.duration = duration


def build(
    graph_data: dict, bb_data: list, optimizer: stk.Optimizer
) -> stk.ConstructedMolecule | None:
    """
    Build the molecule of the graph, or None if its topology type can't be
    built yet.

    Raises:
        BuildError: If the graph has no type or no vertices.
        ValueError: If the building blocks or graph are not valid.
    """
    topology_type = TOPOLOGY_TYPES.get(graph_data["type"])
    if topology_type is None:
        raise BuildError("Select a topology graph type")
    if not topology_type.supported:
        return None  # nothing to build until the type has a molecule builder
    if not graph_data["vertices"]:
        raise BuildError("Add vertices to the graph", "warning", duration=4000)
    building_blocks = bbs_from_data(bb_data, graph_data)
    return topology_type.build_molecule(graph_data, building_blocks, optimizer)
