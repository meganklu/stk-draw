"""
Topology Graph Rendering Callbacks
==================================


Callbacks for rendering the topology graph view.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    no_update,
)
from topology_graph.topology_graph import TopologyGraph
from mesh_states.topology_graph import (
    edge_n_lines,
    edges_mesh_state,
    vertices_mesh_state,
)
from utils.geometry import parallel_line_half_width
from mesh_states.selection import (
    highlight_spheres_mesh_state,
    highlight_tubes_mesh_state,
)
from mesh_states.empty import EMPTY_MESH_STATE, EMPTY_COLORED_MESH_STATE
import time


@callback(
    Output("graph-edges-mesh", "state"),
    Output("graph-vertices-mesh", "state"),
    Output("graph-loading-overlay", "visible"),
    Input("graph", "data"),
    Input("graph-tube-radius", "data"),
    Input("graph-sphere-radius", "data"),
    Input("graph-view-settled", "data"),
)
def render_graph(graph_data, tube_radius, sphere_radius, vtk_settled):
    graph = TopologyGraph.from_dict(graph_data)
    return (
        edges_mesh_state(graph, tube_radius, sphere_radius),
        vertices_mesh_state(graph, sphere_radius),
        False,
    )


@callback(
    Output("graph-highlight-vertices-mesh", "state"),
    Output("graph-highlight-vertices-rep", "actor"),
    Input("graph-selected-vertices", "data"),
    Input("graph-sphere-radius", "data"),
    Input("graph", "data"),
)
def render_selected_vertices(selected_vertices, sphere_radius, graph_data):
    if selected_vertices is None:
        return no_update, {"visibility": False}
    graph = TopologyGraph.from_dict(graph_data)
    positions = []
    for id in selected_vertices:
        positions.append(graph.get_vertex(id).position)
    return highlight_spheres_mesh_state(positions, sphere_radius), {
        "visibility": True
    }


@callback(
    Output("graph-highlight-edges-mesh", "state"),
    Output("graph-highlight-edges-rep", "actor"),
    Input("graph-selected-edges", "data"),
    Input("graph-tube-radius", "data"),
    Input("graph-sphere-radius", "data"),
    Input("graph", "data"),
)
def render_selected_edges(selected_edges, tube_radius, sphere_radius, graph_data):
    if selected_edges is None:
        return no_update, {"visibility": False}
    graph = TopologyGraph.from_dict(graph_data)
    return (
        highlight_tubes_mesh_state(
            [
                (
                    graph.get_vertex(vertex1_id).position,
                    graph.get_vertex(vertex2_id).position,
                )
                for vertex1_id, vertex2_id in selected_edges
            ],
            tube_radius,
            [
                parallel_line_half_width(
                    edge_n_lines(
                        graph.get_edge(vertex1_id, vertex2_id).num_connections
                    ),
                    sphere_radius,
                    tube_radius,
                )
                for vertex1_id, vertex2_id in selected_edges
            ],
        ),
        {"visibility": True},
    )


@callback(
     Output("graph-view", "triggerResetCamera"),
     Input("graph-edges-mesh", "state"),
     Input("graph-vertices-mesh", "state"),
     State("graph-drag-info", "data"),
     prevent_initial_call=True,
)
def reset_graph_camera_rendered(edges_mesh_state, vertices_mesh_state, drag):
    if drag and drag["dragging"]:
        return no_update
    return time.time()


@callback(
     Output("graph-card", "data-status"),
     Input("graph-edges-mesh", "state"),
     Input("graph-vertices-mesh", "state"),
)
def set_graph_card_color(edges_mesh_state, vertices_mesh_state):
    if edges_mesh_state == EMPTY_MESH_STATE and vertices_mesh_state == EMPTY_COLORED_MESH_STATE:
        return "danger"
    return "primary"
