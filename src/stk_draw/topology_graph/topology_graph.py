from collections import abc

import networkx as nx
import numpy as np
from topology_types.registry import TOPOLOGY_TYPES
from topology_graph.edge import Edge
from topology_graph.vertex import Vertex

DEFAULT_PALETTE = (
    (31, 119, 180),
    (255, 127, 14),
    (44, 160, 44),
    (214, 39, 40),
    (148, 103, 189),
    (140, 86, 75),
    (227, 119, 194),
    (127, 127, 127),
    (188, 189, 34),
    (23, 190, 207),
)


class TopologyGraph:
    """
    Represents a topology graph.
    """

    def __init__(self, type: str, name: str = "") -> None:
        """
        Initialize a :class:`.TopologyGraph`.
        """
        if name == "":
            if type:
                self._name = type + "_topology_graph"
            else:
                self._name = "topology_graph"
        else:
            self._name = name

        self._type = type

        # vertex_id -> Vertex
        self._vertices = {}

        # vertex_id -> dictionary of {vertex_id -> Edge}
        self._adjacency_list = {}

        # vertex type -> [r, g, b]
        self._vertex_type_colors = {}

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
    def name(self, name: str):
        """
        Change the name of the topology graph.
        """
        self._name = name

    @property
    def type(self) -> str:
        """
        Get the type.

        Returns:
            The type of the :class:`TopologyGraph`.
        """
        return self._type

    @type.setter
    def type(self, type: str):
        """
        Change the type of the topology graph.
        """
        self._type = type

    @property
    def vertex_type_colors(self) -> dict[str, list[int]]:
        """
        Get a copy of the vertex type -> RGB color mapping.

        Returns:
            A dictionary mapping :class:`Vertex` type to color.
        """
        return {
            vertex_type: list(color)
            for vertex_type, color in self._vertex_type_colors.items()
        }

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

    def get_vertex_degree(self, vertex_id: int) -> int:
        """
        Get the number of stk edges connected to a vertex.

        Parameters:
            vertex_id:
                The id of the vertex.

        Returns:
            The number of connections of the vertex (each connection is one
            stk edge).
        """
        return sum(
            edge.num_connections
            for edge in self._adjacency_list[vertex_id].values()
        )

    def get_vertex_edge_neighbors(
        self, vertex_id: int, id_map: dict[int, int] | None = None
    ) -> list[int]:
        """
        Get the neighbor at the other end of each stk edge of a vertex.

        stk numbers a vertex's edges in the order of the edge prototypes,
        which are written sorted by (vertex1_id, vertex2_id) with one
        prototype per connection. Entry ``i`` is the neighbor reached by
        edge ``i``, i.e. by ``aligner_edge=i``.

        Parameters:
            vertex_id:
                The id of the vertex.

            id_map:
                Optional old id -> new id map. If given, edges are ordered
                by the new ids and the new neighbor ids are returned.

        Returns:
            The neighbor id of each edge of the vertex, in stk order.
        """

        def mapped(id: int) -> int:
            return id_map[id] if id_map is not None else id

        connections = []
        for neighbor_id, edge in self._adjacency_list[vertex_id].items():
            pair = tuple(sorted((mapped(vertex_id), mapped(neighbor_id))))
            connections.append((pair, mapped(neighbor_id), edge.num_connections))
        neighbors = []
        for _, neighbor_id, num_connections in sorted(connections):
            neighbors.extend([neighbor_id] * num_connections)
        return neighbors

    def _aligner_targets(
        self, vertex_ids: abc.Iterable[int]
    ) -> dict[int, tuple[int, int] | None]:
        """
        Get the neighbor each vertex's aligner edge points to.

        Returns:
            vertex id -> (neighbor id, which connection to that neighbor),
            or None if the aligner edge doesn't point to an edge.
        """
        targets = {}
        for vertex_id in vertex_ids:
            neighbors = self.get_vertex_edge_neighbors(vertex_id)
            index = self._vertices[vertex_id].aligner_edge
            if 0 <= index < len(neighbors):
                neighbor_id = neighbors[index]
                targets[vertex_id] = (
                    neighbor_id,
                    neighbors[:index].count(neighbor_id),
                )
            else:
                targets[vertex_id] = None
        return targets

    @staticmethod
    def _aligner_index(
        neighbors: list[int], target: tuple[int, int] | None
    ) -> int:
        """
        Get the index of a (neighbor id, connection) target in ``neighbors``.

        Returns:
            The index, or 0 if the target isn't in ``neighbors``.
        """
        if target is None:
            return 0
        neighbor_id, occurrence = target
        indices = [i for i, n in enumerate(neighbors) if n == neighbor_id]
        if not indices:
            return 0
        # If that connection was removed, keep the same neighbor
        return indices[min(occurrence, len(indices) - 1)]

    def _restore_aligner_targets(
        self, targets: dict[int, tuple[int, int] | None]
    ) -> None:
        """
        Re-point aligner edges at their targets after the edges changed.
        """
        for vertex_id, target in targets.items():
            if vertex_id not in self._vertices:
                continue
            self._vertices[vertex_id].aligner_edge = self._aligner_index(
                self.get_vertex_edge_neighbors(vertex_id), target
            )

    def get_vertex_type_color(self, vertex_type: str) -> list[int] | None:
        """
        Get the color for a vertex type.

        Parameters:
            type:
                The vertex type.

        Returns:
            The color of the vertex type.
            None if the vertex type does not exist or does not have a color.
        """
        color = self._vertex_type_colors.get(vertex_type)
        return None if color is None else list(color)

    def set_vertex_type_color(
        self, vertex_type: str, color: abc.Sequence[int]
    ) -> None:
        """
        Set the color for a vertex type (changes every vertex of that type).
        """
        self._vertex_type_colors[vertex_type] = color

    def _ensure_vertex_type_color(self, vertex_type: str) -> list[int]:
        """
        Return the vertex type's color, assigning the next unused palette color if needed.
        """
        if vertex_type not in self._vertex_type_colors:
            used = {tuple(c) for c in self._vertex_type_colors.values()}
            unused = [c for c in DEFAULT_PALETTE if c not in used]
            color = (
                unused[0]
                if unused
                else DEFAULT_PALETTE[
                    len(self._vertex_type_colors) % len(DEFAULT_PALETTE)
                ]
            )
            self._vertex_type_colors[vertex_type] = list(color)
        return self._vertex_type_colors[vertex_type]

    def add_vertex(
        self,
        position: abc.Sequence[tuple[float, float, float]],
        vertex_type: str,
    ) -> Vertex:
        """
        Adds a vertex.

        Parameters:
            position:
                The position of the vertex.

            vertex_type:
                The stk Vertex subclass of the vertex.

        Returns:
            The :class:`Vertex` added to the graph.
        """
        vertex = Vertex(self._next_vertex_id, position, vertex_type)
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

        # Adding an edge can shift the edge indices of both vertices
        targets = self._aligner_targets((vertex1_id, vertex2_id))

        # Check if the edge already exists
        if vertex2_id in self._adjacency_list[vertex1_id]:
            edge = self._adjacency_list[vertex1_id][vertex2_id]
            edge.increment_connections()
        else:
            edge = Edge(vertex1_id, vertex2_id)
            self._adjacency_list[vertex1_id][vertex2_id] = edge
            self._adjacency_list[vertex2_id][vertex1_id] = edge
        self._restore_aligner_targets(targets)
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
        # Removing an edge can shift or remove the aligner edges of both vertices
        targets = self._aligner_targets((vertex1_id, vertex2_id))

        if remove_all:
            edge.num_connections = 0
        else:
            edge.decrement_connections()

        if edge.num_connections == 0:
            # Remove from the adjacency list
            self._adjacency_list[vertex1_id].pop(vertex2_id)
            self._adjacency_list[vertex2_id].pop(vertex1_id)

        self._restore_aligner_targets(targets)
        return edge

    def set_vertex_positions(
        self,
        vertex_ids: list[int],
        positions: list[np.ndarray],
    ) -> None:
        """
        Set vertex positions.

        Parameters:
            vertex_ids:
                The ids of the vertices.

            positions:
                The new positions of the vertices.
        """
        for index, id in enumerate(vertex_ids):
            vertex = self.get_vertex(id)
            if vertex:
                vertex.position = positions[index]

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
            colors.append(self._ensure_vertex_type_color(vertex.type))
        return (
            np.array(ids),
            np.array(positions).reshape(-1, 3),
            np.array(types),
            np.array(colors, dtype=np.uint8).reshape(-1, 3),
        )

    def get_edge_info(self) -> tuple[np.ndarray, np.ndarray]:
        """
        Get edge information in a tuple of arrays.

        Returns:
            A tuple of arrays for the vertex ids (ids of vertex1 and vertex2)
            and number of connections.
        """
        edges = []
        for vertex1_id, list in self._adjacency_list.items():
            for vertex2_id, edge in list.items():
                # Avoid adding duplicate edges by only adding to the arrays
                # when vertex1_id is the vertex1_id stored in the edge (lower number id)
                if vertex1_id == edge.vertex1_id:
                    edges.append((edge.vertex_ids, edge.num_connections))
        # Sorted to match the stk edge order (see get_vertex_edge_neighbors)
        edges.sort(key=lambda e: tuple(e[0]))
        vertex_ids = [ids for ids, _ in edges]
        connections = [num for _, num in edges]
        return (np.array(vertex_ids).reshape(-1, 2), np.array(connections))

    def get_pyvista_info(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Get points, lines, and colors for a PyVista PolyData object.

        Returns:
            A tuple of arrays for the vertex positions (points), vertex indices of the edges (adjusted for removed vertices and with a 2 before each vertex pair; lines), and vertex colors.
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

    def canonical_id_map(self) -> dict[int, int]:
        """
        Map old vertex ids to canonical vertex ids.
        Canonical vertex ids are contiguous from 0 and ordered by number of edges.
        Vertices with the most connections are first. Ties are broken by vertex type then by old id number.

        Returns:
            A dictionary mapping old vertex id -> new vertex id.
        """

        order = sorted(
            self._vertices,
            key=lambda vertex_id: (
                -self.get_vertex_degree(vertex_id),
                self._vertices[vertex_id].type,
                vertex_id,
            ),
        )
        return {old_id: new_id for new_id, old_id in enumerate(order)}

    def to_dict(self) -> dict:
        """
        Get a dictionary version of the graph information with canonical vertex ids.
        Canonical vertex ids are contiguous from 0 and ordered by number of edges.
        """
        id_map = self.canonical_id_map()

        # Vertices in canonical id order
        vertices = []
        for old_id in sorted(self._vertices, key=id_map.__getitem__):
            vertex_dict = self._vertices[old_id].to_dict()
            vertex_dict["id"] = id_map[old_id]
            # Renumbering can reorder the vertex's edges, so keep the aligner
            # edge pointing at the same neighbor
            target = self._aligner_targets((old_id,))[old_id]
            if target is not None:
                target = (id_map[target[0]], target[1])
            vertex_dict["aligner_edge"] = self._aligner_index(
                self.get_vertex_edge_neighbors(old_id, id_map), target
            )
            vertices.append(vertex_dict)

        # Get a list of the edges (only adding each edge once)
        edges = []
        for vertex1_id, list in self._adjacency_list.items():
            for vertex2_id, edge in list.items():
                if vertex1_id != edge.vertex1_id:
                    continue
                new_vertex1_id, new_vertex2_id = sorted(
                    (id_map[vertex1_id], id_map[vertex2_id])
                )
                # New edge to prevent corrupting the graph when looping through
                remapped = Edge(
                    new_vertex1_id, new_vertex2_id, edge.num_connections
                )
                edges.append(remapped.to_dict())
        # Sorted to match the stk edge order (see get_vertex_edge_neighbors)
        edges.sort(key=lambda e: (e["vertex1_id"], e["vertex2_id"]))

        return {
            "name": self._name,
            "type": self._type,
            "next_vertex_id": len(vertices),
            "vertex_type_colors": {
                type: [int(c) for c in color]
                for type, color in self._vertex_type_colors.items()
            },
            "vertices": vertices,
            "edges": edges,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TopologyGraph":
        """
        Create a :class:`.TopologyGraph` object from a dictionary.
        """
        graph = cls(name=data["name"], type=data["type"])
        graph._next_vertex_id = data["next_vertex_id"]
        for vertex_type, color in data.get("vertex_type_colors", {}).items():
            graph.set_vertex_type_color(vertex_type, color)
        for vertex_data in data["vertices"]:
            vertex = Vertex.from_dict(vertex_data)
            graph._ensure_vertex_type_color(vertex.type)
            graph._vertices[vertex.id] = vertex
            graph._adjacency_list[vertex.id] = {}
        for edge_data in data["edges"]:
            edge = Edge.from_dict(edge_data)
            graph._adjacency_list[edge.vertex1_id][edge.vertex2_id] = edge
            graph._adjacency_list[edge.vertex2_id][edge.vertex1_id] = edge
        return graph

    @classmethod
    def from_stk_code(
        cls,
        name: str,
        type: str,
        stk_class: abc.Callable,
    ) -> "TopologyGraph":
        """Create a :class:`.TopologyGraph` object from a code block."""

        vps = stk_class._vertex_prototypes  # type: ignore[attr-defined] # noqa: SLF001
        eps = stk_class._edge_prototypes  # type: ignore[attr-defined] # noqa: SLF001

        # Neighbor of each stk edge of each vertex, in stk order
        stk_neighbors = {vertex.get_id(): [] for vertex in vps}
        for edge in eps:
            vertex1_id, vertex2_id = edge.get_vertex1_id(), edge.get_vertex2_id()
            stk_neighbors[vertex1_id].append(vertex2_id)
            stk_neighbors[vertex2_id].append(vertex1_id)

        vertices = []
        aligner_targets = {}
        for vertex in vps:
            vertex_id = vertex.get_id()
            vertices.append(
                {
                    "id": vertex_id,
                    "position": vertex.get_position(),
                    "type": vertex.__class__.__name__,
                    "use_neighbor_placement": bool(
                        getattr(vertex, "_use_neighbor_placement", True)
                    ),
                }
            )
            # Edges are reordered below, so remember the aligner edge's neighbor
            neighbors = stk_neighbors[vertex_id]
            index = getattr(vertex, "_aligner_edge", 0)
            if 0 <= index < len(neighbors):
                aligner_targets[vertex_id] = (
                    neighbors[index],
                    neighbors[:index].count(neighbors[index]),
                )

        edges = {}
        for edge in eps:
            pair = tuple(
                sorted((edge.get_vertex1_id(), edge.get_vertex2_id()))
            )
            if pair in edges:
                edges[pair]["num_connections"] += 1
            else:
                edges[pair] = {
                    "vertex1_id": pair[0],
                    "vertex2_id": pair[1],
                    "num_connections": 1,
                }

        dict = {
            "name": name,
            "type": type,
            "next_vertex_id": len(vps),
            "vertices": vertices,
            "edges": list(edges.values()),
        }

        graph = cls.from_dict(dict)
        graph._restore_aligner_targets(aligner_targets)
        return graph

    def to_code_block(self) -> str:
        """Write topology graph to string."""

        name = ''.join(word.capitalize() for word in self._name.split("_"))

        parent = (
            str(TOPOLOGY_TYPES[self._type].base_class)
            .replace("._internal.topology_graphs", "")
            .replace("<class '", "")
            .replace("'>", "")
            .replace(f".{self._type}.{self._type}", f".{self._type}")
        )

        if self._type == "cage":
            vertex_prototypes = "    _vertex_prototypes = [\n"
            for vertex_id, vertex in self._vertices.items():
                vertex_prototypes += (
                    f"        stk.{self._type}.{vertex._type}(\n"
                    f"            id={vertex_id},\n"
                    f"            position=np.array({vertex._position}),\n"
                    f"            use_neighbor_placement={vertex._use_neighbor_placement},\n"
                    f"            aligner_edge={vertex._aligner_edge},\n"
                    "        ),\n"
                )
            vertex_prototypes += "    ]\n"

            edge_prototypes = "    _edge_prototypes = [\n"
            count = 0
            for vertex_ids, num_connection in zip(
                *self.get_edge_info(),
                strict=True,
            ):
                for i in range(num_connection):
                    edge_prototypes += (
                        "        stk.Edge(\n"
                        f"            id={count},\n"
                        f"            vertex1=_vertex_prototypes[{vertex_ids[0]}],\n"
                        f"            vertex2=_vertex_prototypes[{vertex_ids[1]}],\n"
                        "        ),\n"
                    )
                    count += 1

            edge_prototypes += "    ]\n"

            string = (
                "# Topology graph generated by stk-draw (Megan K. Lu, Andrew Tarzia)\n"
                "import stk\n"
                "import numpy as np\n\n"
                f"class {name}({parent}):\n"
                f"{vertex_prototypes}\n\n"
                f"{edge_prototypes}\n"
            )

        else:
            string = "This is not implemented yet, sorry!"

        return string

    def clean_up_layout(self, seed: int = 10, scale: float = 1) -> None:
        """Change vertex positions with networkx layout."""

        nx_graph = nx.MultiGraph()

        for vertex in self._vertices:
            nx_graph.add_node(vertex)

        vertex_map = []
        for vertex_ids, num_connection in zip(
            *self.get_edge_info(),
            strict=True,
        ):
            for i in range(num_connection):
                vertex_map.append((vertex_ids[0], vertex_ids[1]))

        nx_graph.add_edges_from(vertex_map)

        nxpos = nx.spring_layout(nx_graph, dim=3, seed=seed)
        nxpos = {
            nidx: np.array(nxpos[nidx]) * float(scale)
            for nidx in nx_graph.nodes
        }

        self.set_vertex_positions(list(nxpos.keys()), list(nxpos.values()))
