from collections import abc
from dataclasses import dataclass, field
from itertools import count

@dataclass
class Edge:
    """
    Represents an edge in a topology graph.
    """

    _vertex1_id: int
    _vertex2_id: int
    _num_connections: int = 1

    def __post_init__(self):
        # Set the lower vertex id number as vertex1_id
        if self._vertex1_id > self._vertex2_id:
            temp = self._vertex1_id
            self._vertex1_id = self._vertex2_id
            self._vertex2_id = temp

    @property
    def vertex_ids(self) -> abc.Sequence[tuple[int, int]]:
        """
        Get the ids of the vertices connected by the edge.

        Returns:
            The ids of a :class:`.Vertex`.
        """
        return [self._vertex1_id, self._vertex2_id]

    @property
    def vertex1_id(self) -> int:
        """
        Get the id of the first vertex.

        Returns:
            The id of the first vertex.
        """
        return self._vertex1_id

    @property
    def vertex2_id(self) -> int:
        """
        Get the id of the second vertex.

        Returns:
            The id of the second vertex.
        """
        return self._vertex2_id

    @property
    def num_connections(self) -> int:
        """
        Get the number of connections between the vertices.
        
        Returns:
            The number of connections between the vertices.
        """
        return self._num_connections

    @num_connections.setter
    def num_connections(self, num_connections: int) -> None:
        """
        Set the number of connections between the vertices to a specified value.

        Parameters:
            num_connections:
                The number of connections between the vertices.
        """
        self._num_connections = num_connections

    def increment_connections(self) -> None:
        """
        Increment the number of connections between the vertices  
        """
        self._num_connections += 1

    def decrement_connections(self) -> None:
        """
        Decrement the number of connections between the vertices  
        """
        self._num_connections -= 1

    def to_dict(self) -> dict:
        """
        Get a dictionary version of the edge information.
        """
        return {
            "vertex1_id": self._vertex1_id,
            "vertex2_id": self._vertex2_id,
            "num_connections": self._num_connections,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Edge":
        """
        Create an :class:`.Edge` object from a dictionary.
        """
        return cls(data["vertex1_id"], data["vertex2_id"], data["num_connections"])