"""
Topology Graph Editing Callbacks
================================


Callbacks for adding, changing, moving and deleting vertices and
edges.
"""

from dash import (
    callback,
    clientside_callback,
    ctx,
    Input,
    Output,
    State,
    no_update,
    ClientsideFunction,
    Patch,
)
from dash.exceptions import PreventUpdate
from topology_graph.topology_graph import TopologyGraph
from utils.graph_selection import (
    closest_vertex,
)
from settings.interaction_modes import (
    navigate_interaction,
    manipulate_interaction,
)
from components.common.notification import notify
import numpy as np


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("graph-vertex-type-select", "value"),
    State("graph", "data"),
    State("graph-selected-vertices", "data"),
    State("graph-selected-edges", "data"),
    prevent_initial_call=True,
)
def change_vertex_type(vertex_type, graph_data, selected_vertices, selected_edges):
    if selected_vertices is None or not vertex_type:
        raise PreventUpdate
    graph = TopologyGraph.from_dict(graph_data)
    changes = []
    for id in selected_vertices:
        vertex = graph.get_vertex(id)
        if vertex.type != vertex_type:
            changes.append((id, vertex.type))
            vertex.type = vertex_type
    if not changes:
        raise PreventUpdate
    id_map = graph.canonical_id_map()
    mapped_selected = [id_map[old_id] for old_id in selected_vertices]
    mapped_edges = selected_edges and [
        sorted((id_map[vertex1_id], id_map[vertex2_id]))
        for vertex1_id, vertex2_id in selected_edges
    ]
    message = "\n".join(
        f"Vertex {id_map[id]}: {old_type} → {vertex_type}"
        for id, old_type in changes
    )
    return graph.to_dict(), mapped_selected, mapped_edges, notify(message, "success", duration=3000)


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("graph-add-vertex-button", "n_clicks"),
    State("graph-vertex-type-select", "value"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def add_vertex(n_clicks, vertex_type, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    next_position = (n_clicks - 1) * 0.05
    vertex = graph.add_vertex(
        [next_position, next_position, next_position], vertex_type
    )
    x, y, z = vertex.position
    id_map = graph.canonical_id_map()
    mapped_selected = id_map[vertex.id]
    return (
        graph.to_dict(),
        [mapped_selected],
        notify(
            f"Added vertex {mapped_selected}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
            "success",
            duration=3000,
        ),
    )


@callback(
    Output("graph-add-vertex-button", "disabled"),
    Input("graph-vertex-type-select", "value"),
)
def enable_add_vertex_button(vertex_type):
    if vertex_type:
        return False
    return True


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("graph-vertex-type-select", "value", allow_duplicate=True),
    Input("graph-delete-button", "n_clicks"),
    State("graph", "data"),
    State("graph-selected-vertices", "data"),
    State("graph-selected-edges", "data"),
    prevent_initial_call=True,
)
def delete_selection(
    n_clicks,
    graph_data,
    selected_vertices,
    selected_edges,
):
    if not selected_vertices and not selected_edges:
        raise PreventUpdate

    graph = TopologyGraph.from_dict(graph_data)
    message = []
    # Edges first because removing a vertex also removes its edges
    for vertex1_id, vertex2_id in selected_edges or []:
        graph.remove_edge(vertex1_id, vertex2_id)
        message.append(
            f"Removed one connection of the edge between vertex {vertex1_id} and vertex {vertex2_id}"
        )
    if selected_vertices:
        for id in selected_vertices:
            graph.remove_vertex(id)
        message.append(f"Removed vertices {selected_vertices}")
    return (
        graph.to_dict(),
        None,
        None,
        notify("\n".join(message), "success", duration=3000),
        None,
    )


@callback(
    Output("graph-delete-button", "disabled"),
    Input("graph-selected-vertices", "data"),
    Input("graph-selected-edges", "data"),
)
def enable_delete(selected_vertices, selected_edges):
    if selected_vertices or selected_edges:
        return False
    return True


@callback(
    Output("graph-vertex-settings-button", "disabled"),
    Output("graph-vertex-settings-popover", "disabled"),
    Input("graph-selected-vertices", "data"),
)
def enable_vertex_settings(selected_vertices):
    return not selected_vertices, not selected_vertices


@callback(
    Output("graph-neighbor-placement-switch", "checked"),
    Output("graph-aligner-edge-input", "value"),
    Output("graph-aligner-edge-input", "max"),
    Output("graph-aligner-edge-input", "disabled"),
    Output("graph-aligner-edge-input", "description"),
    Input("graph-vertex-settings-popover", "opened"),
    Input("graph-selected-vertices", "data"),
    Input("graph", "data"),
)
def show_vertex_settings(opened, selected_vertices, graph_data):
    """Fill the vertex settings with the selected vertices' values."""
    if not selected_vertices:
        raise PreventUpdate
    graph = TopologyGraph.from_dict(graph_data)
    vertices = [graph.get_vertex(id) for id in selected_vertices]
    if any(vertex is None for vertex in vertices):
        raise PreventUpdate

    # The aligner edge must be valid for every selected vertex
    num_edges = min(graph.get_vertex_degree(id) for id in selected_vertices)

    placements = {vertex.use_neighbor_placement for vertex in vertices}
    aligner_edges = {vertex.aligner_edge for vertex in vertices}
    checked = placements.pop() if len(placements) == 1 else True
    # Leave the input empty if the vertices have different aligner edges
    value = aligner_edges.pop() if len(aligner_edges) == 1 else None

    if num_edges == 0:
        neighbors = "Connect the vertex to an edge to choose an aligner edge"
    elif len(selected_vertices) == 1:
        neighbors = "\n".join(
            f"Edge {index} → vertex {neighbor_id}"
            for index, neighbor_id in enumerate(
                graph.get_vertex_edge_neighbors(selected_vertices[0])
            )
        )
    else:
        neighbors = f"Choose 0 to {num_edges - 1}"
    return checked, value, max(num_edges - 1, 0), num_edges == 0, neighbors


@callback(
    Output("graph-vertex-settings-popover", "opened", allow_duplicate=True),
    Input("graph-selected-vertices", "data"),
    Input("graph-vertex-settings-popover", "opened"),
    prevent_initial_call=True,
)
def close_vertex_settings(selected_vertices, opened):
    if opened and not selected_vertices:
        return False
    raise PreventUpdate


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("graph-vertex-settings-popover", "opened", allow_duplicate=True),
    # Reset so the next click is a change
    Output("graph-apply-vertex-settings-button", "n_clicks"),
    Input("graph-apply-vertex-settings-button", "n_clicks"),
    State("graph-neighbor-placement-switch", "checked"),
    State("graph-aligner-edge-input", "value"),
    State("graph", "data"),
    State("graph-selected-vertices", "data"),
    prevent_initial_call=True,
)
def apply_vertex_settings(
    n_clicks, use_neighbor_placement, aligner_edge, graph_data, selected_vertices
):
    # Resetting n_clicks to 0 triggers this callback again
    if not n_clicks or not selected_vertices:
        raise PreventUpdate
    graph = TopologyGraph.from_dict(graph_data)
    message = []
    for id in selected_vertices:
        vertex = graph.get_vertex(id)
        vertex.use_neighbor_placement = bool(use_neighbor_placement)
        message.append(
            f"Vertex {id}: use neighbor placement {vertex.use_neighbor_placement}"
        )
        num_edges = graph.get_vertex_degree(id)
        # An empty input keeps each vertex's own aligner edge
        if aligner_edge in (None, "") or num_edges == 0:
            continue
        if not 0 <= int(aligner_edge) < num_edges:
            return (
                no_update,
                notify(
                    f"Vertex {id} has {num_edges} edge(s). Choose an aligner edge between 0 and {num_edges - 1}",
                    "danger",
                    duration=6000,
                ),
                no_update,
                0,
            )
        vertex.aligner_edge = int(aligner_edge)
        neighbor_id = graph.get_vertex_edge_neighbors(id)[vertex.aligner_edge]
        message[-1] += (
            f", aligner edge {vertex.aligner_edge} (to vertex {neighbor_id})"
        )
    return graph.to_dict(), notify("\n".join(message), "success", duration=3000), False, 0


@callback(
    Output("graph-add-vertex-tooltip", "disabled"),
    Output("graph-delete-tooltip", "disabled"),
    Output("graph-open-stk-graph-tooltip", "disabled"),
    Output("graph-vertex-settings-tooltip", "disabled"),
    Input("graph-add-vertex-button", "disabled"),
    Input("graph-delete-button", "disabled"),
    Input("graph-open-stk-graph-button", "disabled"),
    Input("graph-vertex-settings-popover", "disabled"),
)
def enable_graph_tooltips(*disabled):
    return [not d for d in disabled]


@callback(
    Output("graph-view", "interactorSettings"),
    Input("graph-interaction-mode-control", "value"),
)
def set_interaction_mode(mode):
    if mode == "1":
        return navigate_interaction
    return manipulate_interaction


clientside_callback(
    ClientsideFunction(namespace="drag", function_name="set_drag_info"),
    Input("graph-view", "id"),
    Input("graph-interaction-mode-control", "value"),
    prevent_initial_call=True,
)


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graph-drag-origin", "data"),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("graph-vertex-type-select", "value", allow_duplicate=True),
    Input("graph-drag-info", "data"),
    State("graph-drag-origin", "data"),
    State("graph", "data"),
    State("graph-selected-vertices", "data"),
    prevent_initial_call=True,
)
def move_vertex(drag, origin, graph_data, selected_vertices):
    if drag.get("dragId") is None:
        raise PreventUpdate

    graph = TopologyGraph.from_dict(graph_data)
    selected_on_drag = None

    if origin is None or origin["dragId"] != drag["dragId"]:
        if drag.get("grab") is not None:
            # Dragging an unselected vertex selects only that vertex
            vertex_ids, vertex_positions, _, _ = graph.get_vertex_info()
            vertex_id = int(
                closest_vertex(
                    np.array(drag["grab"]), vertex_ids, vertex_positions
                )
            )
            selected_vertices = [vertex_id]
            selected_on_drag = graph.get_vertex(vertex_id)
        elif selected_vertices is None:
            raise PreventUpdate

        # Record where the vertices started after first message of a new drag
        origin = {
            "dragId": drag["dragId"],
            "positions": {
                str(vertex_id): list(
                    map(float, graph.get_vertex(vertex_id).position)
                )
                for vertex_id in selected_vertices
            },
        }

    total = np.array([drag["dx"], drag["dy"], drag["dz"]], dtype=float)
    message = []
    # Moving vertices doesn't change the canonical order, so vertices[i] has id i
    graph_patch = Patch()

    for vertex_id, start in origin["positions"].items():
        vertex = graph.get_vertex(int(vertex_id))
        if vertex is None:
            continue
        position = (np.asarray(start) + total).tolist()
        graph_patch["vertices"][int(vertex_id)]["position"] = position
        x, y, z = position
        message.append(
            f"Moved vertex {vertex_id} to ({x:.2f}, {y:.2f}, {z:.2f})"
        )

    if not drag["dragging"]:
        # Only notify once the drag ends
        notification = notify("\n".join(message), "success", duration=3000)
    else:
        notification = no_update

    if selected_on_drag is not None:
        return (
            graph_patch,
            origin,
            selected_vertices,
            notification,
            selected_on_drag.type,
        )
    return (graph_patch, origin, no_update, notification, no_update)


@callback(
    Output("graph", "data"),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("graph-clean-up-button", "n_clicks"),
    Input("graph-clean-up-popover", "opened"),
    State("graph", "data"),
    State("graph-clean-up-scale-input", "value"),
    prevent_initial_call=True,
)
def clean_up_layout(n_clicks, opened, graph_data, scale):
    if (ctx.triggered_id == "graph-clean-up-popover" and not opened) or ctx.triggered_id == "graph-clean-up-button":
        graph = TopologyGraph.from_dict(graph_data)
        scale = scale if scale else 1
        graph.clean_up_layout(scale=scale)
        return graph.to_dict(), notify(f"Cleaned graph with scale {scale:.2f}", "success", duration=3000)
    raise PreventUpdate
