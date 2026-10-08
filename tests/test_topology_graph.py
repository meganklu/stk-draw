"""
Simple test of a TopologyGraph object
"""

from topology_gui._internal.topology_graph.topology_graph import TopologyGraph
from topology_gui._internal.topology_graph.vertex import Vertex
from topology_gui._internal.topology_graph.edge import Edge

if __name__ == "__main__":
    graph = TopologyGraph()
    print(graph)

    v1 = Vertex(0, [0, 1, 0], "MetalVertex", [255, 0, 0])
    print(v1)
    v2 = Vertex(1, [0, 0, 0.5], "UnaligningVertex", [255, 255, 0])
    v3 = Vertex(2, [0, 2, 0], "CpLigandVertex", [0, 255, 0])

    graph.add_vertex(v1)
    print(graph)
    graph.add_vertex(v2)
    print(graph)
    graph.add_edge(v2, v1)
    print(graph)
    graph.add_edge(v3, v1)
    graph.add_edge(v1, v3)
    graph.add_edge(v1, v3)
    graph.add_edge(v1, v3)
    graph.add_edge(v1, v3)
    graph.add_edge(v1, v3)
    print(graph)
    graph.remove_edge(0, 2)
    print(graph)

    ids, positions, types, colors = graph.get_vertex_info()
    print(ids)
    print(positions)
    print(types)
    print(colors)
    vertex_ids, connections = graph.get_edge_info()
    print(vertex_ids)
    print(connections)