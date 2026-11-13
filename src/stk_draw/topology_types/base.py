"""
Topology Type
=============


What stk-draw knows about one kind of stk topology graph (e.g., cage, polymer).
Each supported type has a module in this package that defines its
:class:`TopologyType`; types without one yet can't build molecules.
"""

import inspect
from collections import abc
from dataclasses import dataclass, field
from types import ModuleType

import stk

# (graph data, building blocks, optimizer) -> constructed molecule
MoleculeBuilder = abc.Callable[
    [dict, abc.Iterable[stk.BuildingBlock] | dict, stk.Optimizer],
    stk.ConstructedMolecule,
]


@dataclass(frozen=True)
class TopologyType:
    """A kind of stk topology graph.

    Attributes:
        key: Id used in the graph data and URLs (e.g., ``"metal_complex"``).
        label: Display name (e.g., ``"Metal complex"``).
        module: The stk subpackage (e.g., ``stk.cage``).
        base_class: The stk topology graph class custom graphs subclass
            (e.g., ``stk.cage.Cage``).
        stk_graphs: stk topology graphs that can be opened, by snake case
            name (e.g., ``{"two_plus_four": stk.cage.TwoPlusFour}``).
        build_molecule: Builds the molecule of a graph of this type, or
            None if this type can't be built yet.
    """

    key: str
    label: str
    module: ModuleType
    base_class: type
    stk_graphs: dict[str, type] = field(default_factory=dict)
    build_molecule: MoleculeBuilder | None = None

    @property
    def supported(self) -> bool:
        """Whether stk-draw can build molecules of this type yet."""
        return self.build_molecule is not None

    @property
    def vertex_classes(self) -> dict[str, type[stk.Vertex]]:
        """The stk vertex classes of this type, by class name."""
        return {
            name: cls
            for name, cls in inspect.getmembers(self.module, inspect.isclass)
            if issubclass(cls, stk.Vertex)
        }

    @property
    def vertex_types(self) -> list[str]:
        """The names of the vertex classes of this type."""
        return list(self.vertex_classes)


def graph_prototypes(
    graph_data: dict, vertex_classes: dict[str, type[stk.Vertex]]
) -> tuple[list[stk.Vertex], list[stk.Edge]]:
    """Get the stk vertex and edge prototypes of a graph.

    Raises:
        ValueError: If a vertex type isn't one of ``vertex_classes``.
    """
    vertex_prototypes = []
    for vertex in graph_data["vertices"]:
        if vertex["type"] not in vertex_classes:
            raise ValueError(
                f"Change vertex type {vertex["type"]} to a "
                f"{graph_data["type"]} vertex type"
            )
        vertex_prototypes.append(
            vertex_classes[vertex["type"]](
                id=vertex["id"],
                position=vertex["position"],
                use_neighbor_placement=False,
                aligner_edge=0,
            )
        )
    vertices = {vertex.get_id(): vertex for vertex in vertex_prototypes}

    edge_prototypes = []
    for edge in graph_data["edges"]:
        for _ in range(edge["num_connections"]):
            edge_prototypes.append(
                stk.Edge(
                    id=len(edge_prototypes),
                    vertex1=vertices[edge["vertex1_id"]],
                    vertex2=vertices[edge["vertex2_id"]],
                    periodicity=(0, 0, 0),
                    position=None,
                )
            )
    return vertex_prototypes, edge_prototypes
