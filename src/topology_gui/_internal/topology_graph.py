import numpy as np

from topology_gui._internal.vertex import Vertex
from topology_gui._internal.edge import Edge

class TopologyGraph:
    """
    Represents a topology graph.
    """

    def __init__(self) -> None:
        """
        Initialize a :class:`.TopologyGraph`.
        """
        # vertex_id -> Vertex
        self._vertices = {}

        # vertex_id -> dictionary of {vertex_id -> Edge}
        self._adjacency_list = {}

    def add_vertex(self, vertex: Vertex) -> None:
        """
        Adds a vertex or replaces an existing: class:`.Vertex` object if the vertex_id already exists.

        Note:
            The edges of the vertex are not changed if the :class:`.Vertex` object is replaced.

        Parameters:
            vertex:
                The :class:`.Vertex` object.
        """
        vertex_id = vertex.get_id()
        if vertex_id in self._vertices:
            self._vertices[vertex_id] = vertex
        else:
            self._vertices[vertex_id] = vertex
            self._adjacency_list[vertex_id] = {}

    def add_edge(
            self, 
            vertex1: Vertex, 
            vertex2: Vertex
    ) -> None:
        """
        Adds an edge or increments the number of connections between two vertices.
        Adds vertices to the graph if missing.

        Parameters:
            vertex1:
                The first vertex the edge is connected to.
            
            vertex2:
                The second vertex the edge is connected to.
        """
        vertex1_id = vertex1.get_id()
        vertex2_id = vertex2.get_id()

        # Add missing vertices
        if vertex1_id not in self._vertices:
            self.add_vertex(vertex1)
        if vertex2_id not in self._vertices:
            self.add_vertex(vertex2)

        # Check if the edge already exists
        if vertex2_id in self._adjacency_list[vertex1_id]:
            self._adjacency_list[vertex1_id][vertex2_id].increment_connections()
        else:
            edge = Edge(vertex1_id, vertex2_id)
            self._adjacency_list[vertex1_id][vertex2_id] = edge
            self._adjacency_list[vertex2_id][vertex1_id] = edge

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
        for vertex2_id, edge in edges:
            self.remove_edge(vertex_id, vertex2_id, True)

        # Remove the vertex from the adjacency list and vertices
        self._adjacency_list.pop(vertex_id)
        return self._vertices.pop(vertex_id)

    def remove_edge(
            self, 
            vertex1_id: int, 
            vertex2_id: int, 
            remove_all: bool = False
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
            edge.set_connections(0)
        else:
            edge.decrement_connections()

        if edge.get_connections() == 0:
            # Remove from the adjacency list
            self._adjacency_list[vertex1_id].pop(vertex2_id)
            self._adjacency_list[vertex2_id].pop(vertex1_id)

        return edge

    def get_vertex_info(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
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
            positions.append(vertex.get_position())
            types.append(vertex.get_type())
            colors.append(vertex.get_color())
        return np.array(ids), np.array(positions), np.array(types), np.array(colors)

    def get_edge_info(self) -> tuple[np.ndarray, np.ndarray]:
        """
        Get edge information in a tuple of arrays.

        Returns:
            A tuple of arrays for the vertex ids (ids of vertex1 and vertex2) and number of connections
        """
        vertex_ids = []
        connections = []
        for vertex1_id, list in self._adjacency_list.items():
            for vertex2_id, edge in list.items():
                # Avoid adding duplicate edges by only adding to the arrays
                # when vertex1_id is the vertex1_id stored in the edge (lower number id)
                if vertex1_id == edge.get_vertex1_id():
                    vertex_ids.append(edge.get_vertex_ids())
                    connections.append(edge.get_connections())
        return np.array(vertex_ids), np.array(connections)

    def __str__(self) -> str:
        return f"Vertices: {dict(self._vertices)}\nAdjacency list: {dict(self._adjacency_list)}"

    def __repr__(self) -> str:
        return str(self)