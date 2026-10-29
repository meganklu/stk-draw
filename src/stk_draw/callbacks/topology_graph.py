"""
Topology Graph Callbacks
========================


Callbacks for editing and rendering the topology graph.

Sections:
    - File
    - Name
    - Type
    - Selection
    - Editing
    - Vertex colors
    - Rendering
"""


from dash import (
    callback,
    clientside_callback,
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
    closest_edge,
)
from stk_utils.topology_types import vertex_types
from mesh_states.topology_graph import (
    edges_mesh_state,
    vertices_mesh_state,
)
from mesh_states.selection import (
    highlight_spheres_mesh_state,
    highlight_tube_mesh_state,
)
from mesh_states.empty import EMPTY_MESH_STATE
from settings.interaction_modes import (
    navigate_interaction,
    manipulate_interaction,
)
from components.view_dropdown import vertex_color_selector
from components.alert import notify
import numpy as np
import json
import base64


# File
@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Input("new-button", "n_clicks"),
    prevent_initial_call=True,
)
def new_graph(n_clicks):
    graph = TopologyGraph("")
    return (
        graph.to_dict(),
        None,
        None,
        notify("New topology graph created", "success"),
    )


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Output("upload-file", "contents"),
    Input("upload-file", "contents"),
    State("upload-file", "filename"),
    prevent_initial_call=True,
)
def open_from_file(contents, filename):
    if not contents:
        raise PreventUpdate
    content_type, content_string = contents.split(",")
    graph_data_string = base64.b64decode(content_string)
    try:
        graph_data = json.loads(graph_data_string)
        graph = TopologyGraph.from_dict(graph_data)
        return (
            graph.to_dict(),
            None,
            None,
            notify(f"Opened topology graph from file {filename}", "success"),
            None,
        )
    except Exception:
        return (
            no_update,
            no_update,
            no_update,
            notify(f"Unable to open file {filename}", "danger"),
            None,
        )


@callback(
    Output("download-file", "data"),
    Output("alerts", "children", allow_duplicate=True),
    Input("save-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def save_to_file(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return (
        dict(
            content=json.dumps(graph_data, indent=4),
            filename=f"{graph.name}_graph.json",
        ),
        notify(
            f"Saved topology graph to file {graph.name}_graph.json", "success"
        ),
    )


@callback(
    Output("save-button", "disabled"),
    Output("graph-to-png-button", "disabled"),
    Input("graph", "data"),
)
def enable_export_graph(graph_data):
    if graph_data["type"] and graph_data["vertices"]:
        return False, False
    return True, True


clientside_callback(
    ClientsideFunction(namespace="export", function_name="export_graphics"),
    Output("graph-to-png-button", "id"),
    Input("graph-to-png-button", "n_clicks"),
    State("topology-graph-view", "id"),
    State("graph", "data"),
    prevent_initial_call=True,
)


# Name
@callback(
    Output("name-input", "value"),
    Input("graph", "data"),
)
def rename(graph_data):
    return graph_data["name"]


@callback(
    Output("name-input", "readonly", allow_duplicate=True),
    Input("name-button", "n_clicks"),
    prevent_initial_call=True,
)
def edit_name(n_clicks):
    return False


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("name-input", "readonly", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Input("name-save-button", "n_clicks"),
    Input("name-input", "n_submit"),
    Input("name-input", "n_blur"),
    State("name-input", "readonly"),
    State("name-input", "value"),
    prevent_initial_call=True,
)
def save_name(button_n_clicks, input_n_submit, input_n_blur, input_readonly, name):
    if input_readonly:
        # Already saved, e.g. blur from clicking the save button
        raise PreventUpdate
    # Change graph name
    graph_patch = Patch()
    graph_patch["name"] = name
    return (
        graph_patch,
        True,
        notify(f"Changed topology graph name to {name}", "success"),
    )


@callback(
    Output("name-input", "readonly", allow_duplicate=True),
    Input("name-input-listener", "event"),
    prevent_initial_call=True,
)
def name_input_double_click(event):
    if event:
        return False

@callback(
    Output("name-button", "style"),
    Output("name-save-button", "style"),
    Input("name-input", "readonly"),
)
def name_buttons(readonly):
    if readonly:
        return {}, {"display": "none"}
    return {"display": "none"}, {}


# Type
@callback(
    Output("type-select", "value"),
    Output("vertex-type-select", "options", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Input("graph", "data"),
    State("type-select", "value"),
    State("selected-vertices", "data"),
    prevent_initial_call=True,
)
def set_type(graph_data, current_type, selected_vertices):
    if graph_data["type"] == current_type:
        if selected_vertices:
            raise PreventUpdate
        return no_update, no_update, ""
    return (
        graph_data["type"],
        vertex_types(graph_data["type"]),
        "",
    )


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("vertex-type-select", "options"),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Input("type-select", "value"),
    prevent_initial_call=True,
)
def change_type(type):
    if not type:
        raise PreventUpdate
    graph_patch = Patch()
    graph_patch["type"] = type
    return (
        graph_patch,
        vertex_types(type),
        "",
        notify(f"Graph type changed to {type}", "success"),
    )


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Input("vertex-type-select", "value"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    prevent_initial_call=True,
)
def change_vertex_type(vertex_type, graph_data, selected_vertices):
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
    message = "\n".join(
        f"Vertex {id_map[id]}: {old_type} → {vertex_type}"
        for id, old_type in changes
    )
    return graph.to_dict(), mapped_selected, notify(message, "success")


# Selection
@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Input("topology-graph-view", "clickInfo"),
    State("select-multiple", "children"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    State("selected-edge", "data"),
    State("vertex-type-select", "value"),
    prevent_initial_call=True,
)
def select_graph(
    info,
    select_multiple,
    graph_data,
    selected_vertices,
    selected_edge,
    selected_type,
):
    if not info or "representationId" not in info:
        raise PreventUpdate

    point = np.array(info["worldPosition"])
    graph = TopologyGraph.from_dict(graph_data)
    vertex_ids, vertex_positions, _, _ = graph.get_vertex_info()

    if info["representationId"] in ("vertices-rep", "highlight-vertex-rep"):
        # Select index of the vertex closest to the mouse click position
        vertex_id = int(closest_vertex(point, vertex_ids, vertex_positions))
        vertex = graph.get_vertex(vertex_id)
        x, y, z = vertex.position
        if selected_vertices is None:
            return (
                no_update,
                [vertex_id],
                None,
                notify(
                    f"Vertex {vertex_id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
                    "info",
                ),
                vertex.type,
            )
        if vertex_id in selected_vertices:
            # Deselect
            selected_vertices.remove(vertex_id)
            return (no_update, selected_vertices or None, None, no_update, "")

        if select_multiple == "Disable select multiple":
            selected_vertices.append(vertex_id)
            if selected_type == vertex.type:
                type = selected_type
            else:
                type = ""
            return (
                no_update,
                selected_vertices,
                None,
                notify(
                    f"Vertex {vertex_id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
                    "info",
                ),
                type,
            )

        # Create new edge
        graph.add_edge(selected_vertices[0], vertex_id)
        id_map = graph.canonical_id_map()
        mapped_selected = [id_map[selected_vertices[0]], id_map[vertex_id]]
        return (
            graph.to_dict(),
            None,
            mapped_selected,
            notify(
                f"Vertex {mapped_selected[1]}: ({x:.2f}, {y:.2f}, {z:.2f})\nAdded a new edge between vertex {mapped_selected[0]} and vertex {mapped_selected[1]}",
                "success",
            ),
            "",
        )

    if info["representationId"] in ("edges-rep", "highlight-edge-rep"):
        edge_vertex_ids, _ = graph.get_edge_info()
        (vertex1_id, vertex2_id) = closest_edge(
            point, vertex_ids, vertex_positions, edge_vertex_ids
        )
        if selected_edge == [vertex1_id, vertex2_id]:
            # Deselect
            return no_update, None, None, no_update, ""
        num_connections = graph.get_edge(
            vertex1_id, vertex2_id
        ).num_connections
        return (
            no_update,
            None,
            [vertex1_id, vertex2_id],
            notify(
                f"Edge between vertex {vertex1_id} and vertex {vertex2_id} with {num_connections} connection(s)",
                "info",
            ),
            "",
        )

    raise PreventUpdate


# Editing
@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Input("add-vertex-button", "n_clicks"),
    State("vertex-type-select", "value"),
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
    return (
        graph.to_dict(),
        [vertex.id],
        notify(
            f"Added vertex {vertex.id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
            "success",
        ),
    )


@callback(
    Output("add-vertex-button", "disabled"),
    Input("vertex-type-select", "value"),
)
def enable_add_vertex_button(vertex_type):
    if vertex_type:
        return False
    return True


@callback(
    Output("add-vertex-tooltip", "style"),
    Input("add-vertex-button", "disabled"),
)
def enable_add_vertex_tooltip(disabled):
    if disabled:
        return {}
    return {"display": "none"}


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Input("delete-button", "n_clicks"),
    Input("key-listener", "n_events"),
    State("key-listener", "event"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    State("selected-edge", "data"),
    State("name-input", "readonly"),
    prevent_initial_call=True,
)
def delete(
    n_clicks,
    n_events,
    event,
    graph_data,
    selected_vertices,
    selected_edge,
    name_input,
):
    if n_clicks or (event.get("key") == "Backspace" and name_input):
        graph = TopologyGraph.from_dict(graph_data)
        if selected_vertices:
            for id in selected_vertices:
                graph.remove_vertex(id)
            return (
                graph.to_dict(),
                None,
                no_update,
                notify(f"Removed vertices {selected_vertices}", "success"),
                "",
            )
        if selected_edge:
            graph.remove_edge(selected_edge[0], selected_edge[1])
            return (
                graph.to_dict(),
                no_update,
                None,
                notify(
                    f"Removed one connection of the edge between vertex {selected_edge[0]} and vertex {selected_edge[1]}",
                    "success",
                ),
                "",
            )
    raise PreventUpdate


@callback(
    Output("delete-button", "disabled"),
    Input("selected-vertices", "data"),
    Input("selected-edge", "data"),
)
def enable_delete(selected_vertices, selected_edge):
    if selected_vertices or selected_edge:
        return False
    return True


@callback(
    Output("delete-tooltip", "style"),
    Input("delete-button", "disabled"),
)
def enable_delete_tooltip(disabled):
    if disabled:
        return {}
    return {"display": "none"}

@callback(
    Output("topology-graph-view", "interactorSettings"),
    Input("interaction-mode-radios", "value"),
)
def update_interaction_mode(mode):
    if mode == 1:
        return navigate_interaction
    return manipulate_interaction


clientside_callback(
    ClientsideFunction(namespace="drag", function_name="set_drag_info"),
    Output("topology-graph-view", "id"),
    Input("topology-graph-view", "id"),
    Input("interaction-mode-radios", "value"),
    prevent_initial_call=True,
)


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("drag-origin", "data"),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Input("drag-info", "data"),
    State("drag-origin", "data"),
    State("graph", "data"),
    State("selected-vertices", "data"),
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

    if drag["dragging"]:
        # Only notify once the drag ends
        if selected_on_drag is not None:
            return (
                graph_patch,
                origin,
                selected_vertices,
                no_update,
                selected_on_drag.type,
            )
        return (graph_patch, origin, no_update, no_update, no_update)

    return (
        graph_patch,
        origin,
        None,
        notify("\n".join(message), "success"),
        "",
    )


# Vertex colors
@callback(
    Output("vertex-colors-modal-button", "disabled"),
    Input("graph", "data"),
)
def enable_color_modal(graph_data):
    if graph_data and graph_data["vertex_type_colors"]:
        return False
    return True

@callback(
    Output("vertex-colors-modal", "is_open", allow_duplicate=True),
    Output("vertex-colors-modal-body", "children", allow_duplicate=True),
    Input("vertex-colors-modal-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def open_color_modal(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return True, vertex_color_selector(graph)


@callback(
    Output("vertex-colors-modal-body", "children", allow_duplicate=True),
    Input("reset-vertex-colors-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def reset_color_modal(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return vertex_color_selector(graph)


clientside_callback(
    ClientsideFunction(
        namespace="color", function_name="change_vertex_colors"
    ),
    Output("graph", "data", allow_duplicate=True),
    Input("save-vertex-colors-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)


@callback(
    Output("save-vertex-colors-button", "n_clicks"),
    Input("vertex-colors-modal", "is_open"),
    State("save-vertex-colors-button", "n_clicks"),
)
def save_colors_on_exit(is_open, n_clicks):
    if is_open:
        return no_update
    return n_clicks + 1


# Rendering
@callback(
    Output("edges-mesh", "state"),
    Output("vertices-mesh", "state"),
    Input("graph", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
)
def render_graph(graph_data, tube_radius, sphere_radius):
    graph = TopologyGraph.from_dict(graph_data)
    return (
        edges_mesh_state(graph, tube_radius),
        vertices_mesh_state(graph, sphere_radius),
    )


@callback(
    Output("highlight-vertex-mesh", "state"),
    Output("highlight-vertex-rep", "actor"),
    Input("selected-vertices", "data"),
    Input("sphere-radius", "data"),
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
    Output("highlight-edge-mesh", "state"),
    Output("highlight-edge-rep", "actor"),
    Input("selected-edge", "data"),
    Input("tube-radius", "data"),
    State("graph", "data"),
)
def render_selected_edge(selected_edge, tube_radius, graph_data):
    if selected_edge is None:
        return no_update, {"visibility": False}
    graph = TopologyGraph.from_dict(graph_data)
    return (
        highlight_tube_mesh_state(
            graph.get_vertex(selected_edge[0]).position,
            graph.get_vertex(selected_edge[1]).position,
            tube_radius,
        ),
        {"visibility": True},
    )


@callback(
     Output("reset-graph-camera-button", "n_clicks", allow_duplicate=True),
     Input("edges-mesh", "state"),
     Input("vertices-mesh", "state"),
     State("reset-graph-camera-button", "n_clicks"),
     State("drag-info", "data"),
     prevent_initial_call=True,
)
def reset_graph_camera_rendered(edges_mesh_state, vertices_mesh_state, n_clicks, drag):
    if drag and drag["dragging"]:
        return no_update
    return n_clicks + 1


@callback(
     Output("topology-graph-card", "color"),
     Input("edges-mesh", "state"),
     Input("vertices-mesh", "state"),
)
def set_graph_card_color(edges_mesh_state, vertices_mesh_state):
    if edges_mesh_state == EMPTY_MESH_STATE and vertices_mesh_state == EMPTY_MESH_STATE:
        return "danger"
    return "primary"
