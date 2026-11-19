# TODO: Determine number of connections possible for a given type, restrict type for given stk TopologyGraph subclass, etc.

from collections import abc
from dataclasses import dataclass


@dataclass
class Vertex:
    """
    Represents a vertex in a topology graph.
    """

    _id: int
    _position: abc.Sequence[tuple[float, float, float]]
    _type: str
    # If True, stk updates the vertex position from neighboring functional groups
    _use_neighbor_placement: bool = True
    # Index into the vertex's edges (see TopologyGraph.get_vertex_edge_neighbors)
    # used by stk to align the building block placed on the vertex
    _aligner_edge: int = 0
    # Name of the building block placed on this vertex (None if unassigned)
    _building_block: str | None = None

    @property
    def id(self) -> int:
        """
        Get the id.

        Returns:
            The id of the :class:`Vertex`.
        """
        return self._id

    @property
    def position(self) -> abc.Sequence[tuple[float, float, float]]:
        """
        Get the position.

        Returns:
            The position of the :class:`Vertex`.
        """
        return self._position

    @property
    def type(self) -> str:
        """
        Get the type (stk Vertex subclass).

        Returns:
            The stk Vertex subclass of the :class:`Vertex`.
        """
        return self._type

    @property
    def use_neighbor_placement(self) -> bool:
        """
        Get whether stk updates the vertex position from neighboring
        functional groups.
        """
        return self._use_neighbor_placement

    @property
    def aligner_edge(self) -> int:
        """
        Get the index of the edge used to align the building block.
        """
        return self._aligner_edge

    @id.setter
    def id(self, id: int):
        """
        Change the id of the vertex.
        """
        self._id = id

    @position.setter
    def position(self, position: abc.Sequence[tuple[float, float, float]]):
        """
        Modify the vertex to a certain position.
        """
        self._position = position

    @type.setter
    def type(self, type: str):
        """
        Modify the vertex to a certain position.
        """
        self._type = type

    @use_neighbor_placement.setter
    def use_neighbor_placement(self, use_neighbor_placement: bool):
        self._use_neighbor_placement = use_neighbor_placement

    @aligner_edge.setter
    def aligner_edge(self, aligner_edge: int):
        self._aligner_edge = aligner_edge

    @property
    def building_block(self) -> str | None:
        """
        Get the name of the building block assigned to the vertex.

        Returns:
            The building block name, or None if unassigned.
        """
        return self._building_block

    @building_block.setter
    def building_block(self, building_block: str | None):
        self._building_block = building_block

    def to_dict(self) -> dict:
        """
        Get a dictionary version of the vertex information.
        """
        return {
            "id": int(self._id),
            "position": [float(p) for p in self._position],
            "type": self._type,
            "use_neighbor_placement": bool(self._use_neighbor_placement),
            "aligner_edge": int(self._aligner_edge),
            "building_block": self._building_block,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Vertex":
        """
        Create an :class:`.Vertex` object from a dictionary.
        """
        return cls(
            data["id"],
            data["position"],
            data["type"],
            data.get("use_neighbor_placement", True),
            data.get("aligner_edge", 0),
            data.get("building_block"),
        )
