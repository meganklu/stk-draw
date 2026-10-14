# TODO: change functions to get info for plotly dash

from collections import abc

import numpy as np

from topology_gui._internal.topology_graph.vertex import Vertex
from topology_gui._internal.topology_graph.edge import Edge


class TopologyGraph:
    """
    Represents a topology graph.
    """

    def __init__(self, name: str = None) -> None:
        """
        Initialize a :class:`.TopologyGraph`.
        """
        if name is None:
            name = "topology_graph"
        else:
            self._name = name

        # vertex_id -> Vertex
        self._vertices = {}

        # vertex_id -> dictionary of {vertex_id -> Edge}
        self._adjacency_list = {}

        self._next_vertex_id = 0

    @property
    def name(self) -> str:
        """
        Get the name.

        Returns:
            The name of the :class:`TopologyGraph`.
        """
        return self._name

    @name.setter
    def name(self, name: str = None):
        """
        Change the name of the topology graph.
        """
        self._name = name

    def get_vertex(self, vertex_id: int) -> Vertex:
        """
        Get :class:`Vertex` object by id.

        Parameters:
            vertex_id:
                The id of the vertex.

        Returns:
            The :class:`Vertex` object.
            None if the vertex is not in the graph.
        """
        if vertex_id not in self._vertices:
            return None
        return self._vertices[vertex_id]

    def get_edge(self, vertex1_id: int, vertex2_id: int) -> Edge:
        """
        Get :class:`Edge` object by id.

        Parameters:
            vertex1_id:
                The id of the first vertex the edge is connected to.

            vertex2_id:
                The id of the second vertex the edge is connected to.

        Returns:
            The :class:`Edge` object.
            None if the edge is not in the graph.
        """
        if vertex2_id not in self._adjacency_list[vertex1_id]:
            return None
        return self._adjacency_list[vertex1_id][vertex2_id]

    def add_vertex(
        self,
        position: abc.Sequence[tuple[float, float, float]],
        type: str,
        color: abc.Sequence[tuple[int, int, int]],
    ) -> Vertex:
        """
        Adds a vertex.

        Parameters:
            position:
                The position of the vertex.

            type:
                The stk Vertex subclass of the vertex.

            color:
                The RGB values for the color of the vertex.

        Returns:
            The :class:`Vertex` added to the graph.
        """
        vertex = Vertex(self._next_vertex_id, position, type, color)
        vertex_id = self._next_vertex_id
        self._next_vertex_id += 1
        self._vertices[vertex_id] = vertex
        self._adjacency_list[vertex_id] = {}
        return vertex

    def add_edge(self, vertex1_id: int, vertex2_id: int) -> Edge:
        """
        Adds an edge or increments the number of connections between two vertices.

        Parameters:
            vertex1_id:
                The id of the first vertex the edge is connected to.

            vertex2_id:
                The id of the second vertex the edge is connected to.

        Returns:
            The :class:`Edge` added to the graph.
        """
        # Check if vertices exist
        if vertex1_id not in self._vertices:
            raise ValueError("vertex1_id is not present in the graph")
        if vertex2_id not in self._vertices:
            raise ValueError("vertex2_id is not present in the graph")

        # Check if the edge already exists
        if vertex2_id in self._adjacency_list[vertex1_id]:
            self._adjacency_list[vertex1_id][
                vertex2_id
            ].increment_connections()
            return self._adjacency_list[vertex1_id][vertex2_id]
        else:
            edge = Edge(vertex1_id, vertex2_id)
            self._adjacency_list[vertex1_id][vertex2_id] = edge
            self._adjacency_list[vertex2_id][vertex1_id] = edge
            return edge

    def remove_vertex(self, vertex_id: int) -> Vertex:
        """
        Removes a vertex and all associated edges from a graph.

        Parameters:
            vertex_id:
                The id of the vertex.

        Returns:
            The :class:`Vertex` object removed.
            None if the vertex_id is not in the graph.
        """
        if vertex_id not in self._vertices:
            return None

        # Remove all edges connected to the vertex
        edges = self._adjacency_list[vertex_id]
        for vertex2_id in list(edges.keys()):
            self.remove_edge(vertex_id, vertex2_id, True)

        # Remove the vertex from the adjacency list and vertices
        self._adjacency_list.pop(vertex_id)
        return self._vertices.pop(vertex_id)

    def remove_edge(
        self, vertex1_id: int, vertex2_id: int, remove_all: bool = False
    ) -> Edge:
        """
        Removes an edge from a graph.
        By default, decrements the number of connections between the two vertices and removes the edge if the number of connections is zero.

        Parameters:
            vertex1_id:
                The id of the first vertex the edge is connected to.

            vertex2_id:
                The id of the second vertex the edge is connected to.

            remove_all:
                If False, decrements the number of connections between the two vertices and removes the edge if the number of connections is zero.
                If True, removes the edge regardless of the number of connections.

        Returns:
            The :class:`Edge` object after being removed or modified (connections will be decreased)
            None if the edge is not in the graph.
        """
        if vertex2_id not in self._adjacency_list[vertex1_id]:
            return None

        edge = self._adjacency_list[vertex1_id][vertex2_id]

        if remove_all:
            edge.num_connections = 0
        else:
            edge.decrement_connections()

        if edge.num_connections == 0:
            # Remove from the adjacency list
            self._adjacency_list[vertex1_id].pop(vertex2_id)
            self._adjacency_list[vertex2_id].pop(vertex1_id)

        return edge

    def get_vertex_info(
        self,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Get vertex information in tuple of arrays.

        Returns:
            A tuple of arrays for the vertex ids, positions, types, and colors.
        """
        ids = []
        positions = []
        types = []
        colors = []
        for vertex_id, vertex in self._vertices.items():
            ids.append(vertex_id)
            positions.append(vertex.position)
            types.append(vertex.type)
            colors.append(vertex.color)
        return (
            np.array(ids),
            np.array(positions).reshape(-1, 3),
            np.array(types),
            np.array(colors).reshape(-1, 3),
        )

    def get_edge_info(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Get edge information in a tuple of arrays.

        Returns:
            A tuple of arrays for the vertex ids (ids of vertex1 and vertex2) and number of connections.
        """
        vertex_ids = []
        connections = []
        for vertex1_id, list in self._adjacency_list.items():
            for vertex2_id, edge in list.items():
                # Avoid adding duplicate edges by only adding to the arrays
                # when vertex1_id is the vertex1_id stored in the edge (lower number id)
                if vertex1_id == edge.vertex1_id:
                    vertex_ids.append(edge.vertex_ids)
                    connections.append(edge.num_connections)
        return np.array(vertex_ids).reshape(-1, 2), np.array(connections)

    def get_pyvista_info(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Get points, lines, and colors for a PyVista PolyData object.

        Returns:
            A tuple of arrays for the vertex ids (points), vertex indices of the edges (adjusted for removed vertices and with a 2 before each vertex pair; lines), and colors.
        """
        vertex_ids, vertex_positions, _, vertex_colors = self.get_vertex_info()
        edge_vertex_ids, _ = self.get_edge_info()

        # Map vertex ids -> row indices in vertex_positions
        sorter = np.argsort(vertex_ids)  # indices that would sort vertex_ids
        pos = np.searchsorted(
            vertex_ids, edge_vertex_ids, sorter=sorter
        )  # position of each item in edge_vertex_ids in sorted vertex_ids
        pos = np.clip(
            pos, 0, len(vertex_ids) - 1
        )  # prevents IndexError when an edge refers to an id not in vertex_ids
        edge_vertex_indices = sorter[
            pos
        ]  # convert sorted view back to original view

        # Add 2 in front of each vertex pair
        twos = np.empty((edge_vertex_indices.shape[0], 1))
        twos[:] = 2
        edges = np.hstack((twos, edge_vertex_indices))
        return (
            np.array(vertex_positions, dtype=np.float64),
            np.array(edges, dtype=int),
            np.array(vertex_colors, dtype=np.uint8),
        )

    def to_dict(self) -> dict:
        """
        Get a dictionary version of the graph information.
        """
        # Get a list of the edges (only adding each edge once)
        edges = [
            edge.to_dict()
            for vertex1_id, list in self._adjacency_list.items()
            for edge in list.values()
            if vertex1_id == edge.vertex1_id
        ]
        return {
            "name": self._name,
            "next_vertex_id": self._next_vertex_id,
            "vertices": [
                vertex.to_dict() for vertex in self._vertices.values()
            ],
            "edges": edges,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TopologyGraph":
        """
        Create a :class:`.TopologyGraph` object from a dictionary.
        """
        graph = cls(data["name"])
        graph._next_vertex_id = data["next_vertex_id"]
        for vertex_data in data["vertices"]:
            vertex = Vertex.from_dict(vertex_data)
            graph._vertices[vertex.id] = vertex
            graph._adjacency_list[vertex.id] = {}
        for edge_data in data["edges"]:
            edge = Edge.from_dict(edge_data)
            graph._adjacency_list[edge.vertex1_id][edge.vertex2_id] = edge
            graph._adjacency_list[edge.vertex2_id][edge.vertex1_id] = edge
        return graph
