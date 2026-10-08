import numpy as np

from topology_gui._internal.topology_graph.topology_graph import TopologyGraph
from topology_gui._internal.topology_graph.vertex import Vertex
from topology_gui._internal.topology_graph.edge import Edge
from topology_gui._internal.utilities.utilities import closest_vertex, closest_edge

if __name__ == "__main__":
    graph = TopologyGraph()

    v1 = Vertex(0, [0, 1, 0], "MetalVertex", [255, 0, 0])
    v2 = Vertex(1, [0, 0, 0.5], "UnaligningVertex", [255, 255, 0])
    v3 = Vertex(2, [0, 2, 0], "CpLigandVertex", [0, 255, 0])
    v4 = Vertex(7, [0, -2, 1], "BiDentateLigandVertex", [0, 0, 255])

    graph.add_vertex(v1)
    graph.add_vertex(v2)
    graph.add_edge(v1, v4)
    graph.add_edge(v2, v1)
    graph.add_edge(v3, v1)
    graph.add_edge(v1, v3)
    graph.add_edge(v1, v3)
    graph.add_edge(v1, v3)
    graph.add_edge(v1, v3)
    graph.add_edge(v1, v3)
    graph.remove_edge(0, 2)

    ids, positions, types, colors = graph.get_vertex_info()
    print(ids)
    print(positions)
    print(types)
    print(colors)
    vertex_ids, connections = graph.get_edge_info()
    print(vertex_ids)
    print(vertex_ids.dtype)
    twos = np.empty((vertex_ids.shape[0], 1), dtype=int)
    twos[:] = 2
    print(twos)
    edges = np.hstack((twos, vertex_ids))
    print(edges)
    print(edges.shape)
    print(edges.dtype)
    print(connections)

    print(closest_vertex([0.01, 0.95, -0.02], ids, positions))

    # Map vertex ids -> row indices in vertex_positions
    sorter = np.argsort(ids)
    print(sorter)
    pos = np.searchsorted(ids, vertex_ids, sorter=sorter)
    print(pos)
    pos = np.clip(pos, 0, len(ids) - 1)
    print(pos)
    edge_indices = sorter[pos]
    print(edge_indices)
    if not np.array_equal(ids[edge_indices], vertex_ids):
        raise ValueError("edge_vertex_ids contains ids not present in vertex_ids")

    a = positions[edge_indices[:, 0]]
    b = positions[edge_indices[:, 1]]
    print(a)
    print(b)

    print(closest_edge([0, 1.5, 0], ids, positions, vertex_ids))