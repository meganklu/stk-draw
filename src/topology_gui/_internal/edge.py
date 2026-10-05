# TODO: might do something different to count duplicate edges between two vertices

import typing
import numpy as np

from topology_gui._internal.vertex import Vertex

class Edge:
    """
    Represents an edge in a topology graph.
    """

    def __init__(
            self,
            vertex1_id: int,
            vertex2_id: int,
            connections: int = 1
    ) -> None:
        """
        Initialize a :class:`.Edge`.

        Parameters:
            vertex1_id:
                The id of the first vertex the edge is connected to.
            
            vertex2_id:
                The id of the second vertex the edge is connected to.
            
            connections:
                The number of connections between the vertices.
        """
        # Set the lower number id as vertex1_id
        self._vertex1_id = min(vertex1_id, vertex2_id)
        self._vertex2_id = max(vertex1_id, vertex2_id)
        self._connections = connections

    def clone(self) -> typing.Self:
        """
        Return a clone.
    
        Returns:
            The clone.
        """
        clone = self.__class__.__new__(self.__class__)
        Edge.__init__(self._vertex1_id. self._vertex2_id, self._connections)
        return clone

    def get_vertex_ids(self) -> np.ndarray:
        """
        Get the ids of the vertices connected by the edge.

        Returns:
            The ids of a :class:`.Vertex`.
        """
        return np.array([self._vertex1_id, self._vertex2_id])

    def get_vertex1_id(self) -> int:
        """
        Get the id of the first vertex.

        Returns:
            The id of the first vertex.
        """
        return self._vertex1_id

    def get_vertex2_id(self) -> int:
        """
        Get the id of the second vertex.

        Returns:
            The id of the second vertex.
        """
        return self._vertex2_id

    def get_connections(self) -> int:
        """
        Get the number of connections between the vertices.
        
        Returns:
            The number of connections between the vertices.
        """
        return self._connections

    def set_connections(self, connections: int) -> None:
        """
        Set the number of connections between the vertices to a specified value.

        Parameters:
            connections:
                The number of connections between the vertices.
        """
        self._connections = connections

    def increment_connections(self) -> None:
        """
        Increment the number of connections between the vertices  
        """
        self._connections += 1

    def decrement_connections(self) -> None:
        """
        Decrement the number of connections between the vertices  
        """
        self._connections -= 1

    def __str__(self) -> str:
        return f"Edge(vertex1_id={self._vertex1_id}, vertex2_id={self._vertex2_id}, connections={self._connections}"

    def __repr__(self) -> str:
        return str(self)