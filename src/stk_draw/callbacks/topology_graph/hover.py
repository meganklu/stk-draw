"""
Topology Graph Hover Callbacks
==============================


Callbacks for the topology graph view tooltip.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
)
from topology_graph.topology_graph import TopologyGraph
from utils.graph_selection import (
    closest_vertex,
    closest_edge,
)
import numpy as np


@callback(
    Output("graph-view-tooltip", "label"),
    Output("graph-view-tooltip", "disabled"),
    Input("graph-view", "hoverInfo"),
    State("graph", "data"),
)
def hover_graph(info, graph_data):
    if not info or "representationId" not in info:
        return "", True

    point = np.array(info["worldPosition"])
    graph = TopologyGraph.from_dict(graph_data)
    vertex_ids, vertex_positions, _, _ = graph.get_vertex_info()

    if info["representationId"] in ("graph-vertices-rep", "graph-highlight-vertices-rep"):
        # Select index of the vertex closest to the mouse click position
        vertex_id = int(closest_vertex(point, vertex_ids, vertex_positions))
        vertex = graph.get_vertex(vertex_id)
        x, y, z = vertex.position
        return (
            f"Vertex {vertex_id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
            False
        )

    if info["representationId"] in ("graph-edges-rep", "graph-highlight-edges-rep"):
        edge_vertex_ids, _ = graph.get_edge_info()
        vertex1_id, vertex2_id = sorted(
            int(vertex_id)
            for vertex_id in closest_edge(
                point, vertex_ids, vertex_positions, edge_vertex_ids
            )
        )
        num_connections = graph.get_edge(
            vertex1_id, vertex2_id
        ).num_connections
        return (
           f"Edge between vertex {vertex1_id} and vertex {vertex2_id} with {num_connections} connection(s)",
           False
        )

    return "", True
