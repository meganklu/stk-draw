"""
Topology Graph Callbacks
========================


Callbacks for editing and rendering the topology graph.

Sections:
    - File
    - Name
    - Type
    - Selection
    - Hover
    - Editing
    - Vertex colors
    - Rendering
    - stk code
    - Clean up
    - Open stk graph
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
    ALL,
)
from dash.exceptions import PreventUpdate

from topology_graph.topology_graph import TopologyGraph
from utils.graph_selection import (
    closest_vertex,
    closest_edge,
)
from stk_utils.topology_types import vertex_types
from stk_utils.topology_graphs import TOPOLOGY_GRAPHS, topology_graph_options
from mesh_states.topology_graph import (
    edges_mesh_state,
    vertices_mesh_state,
)
from mesh_states.selection import (
    highlight_spheres_mesh_state,
    highlight_tubes_mesh_state,
)
from mesh_states.empty import EMPTY_MESH_STATE, EMPTY_COLORED_MESH_STATE
from settings.interaction_modes import (
    navigate_interaction,
    manipulate_interaction,
)
from components.topology_graph.modals import vertex_color_selector
from components.common.notification import notify
import numpy as np
import json
import base64
import time


# File
@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("new-button", "n_clicks"),
    Input("open-new-button", "n_clicks"),
    prevent_initial_call=True,
)
def new_graph(file_n_clicks, open_n_clicks):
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
    Output("selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output({"type": "upload-graph-file", "index": ALL}, "contents"),
    Input({"type": "upload-graph-file", "index": ALL}, "contents"),
    State({"type": "upload-graph-file", "index": ALL}, "filename"),
    prevent_initial_call=True,
)
def open_from_file(all_contents, all_filenames):
    """Shared by every ``open_graph_file_item`` upload."""
    contents, filename = next(
        ((c, f) for c, f in zip(all_contents, all_filenames) if c),
        (None, None),
    )
    if not contents:
        raise PreventUpdate
    # Clear every upload so the same file can be opened again
    cleared = [None] * len(all_contents)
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
            cleared,
        )
    except Exception:
        return (
            no_update,
            no_update,
            no_update,
            notify(f"Unable to open file {filename}", "danger"),
            cleared,
        )


@callback(
    Output("download-file", "data"),
    Output("notifications", "sendNotifications", allow_duplicate=True),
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
    Output("graph", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("name-input", "value"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def save_name(name, graph_data):
    old_name = graph_data["name"]
    if name == old_name:
        # The input was set from the graph, not changed by the user
        raise PreventUpdate
    # Change graph name
    graph_patch = Patch()
    graph_patch["name"] = name
    return (
        graph_patch,
        notify(f"Renamed topology graph {old_name} to {name}", "success"),
    )


# Type
@callback(
    Output("type-select", "value"),
    Output("vertex-type-select", "data", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Input("graph", "data"),
    State("type-select", "value"),
    State("selected-vertices", "data"),
    prevent_initial_call=True,
)
def set_type(graph_data, current_type, selected_vertices):
    if not graph_data["type"]:
        return None, [], None
    if graph_data["type"] == current_type:
        if selected_vertices:
            raise PreventUpdate
        return no_update, no_update, None
    return (
        graph_data["type"],
        vertex_types(graph_data["type"]),
        None,
    )


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("vertex-type-select", "data"),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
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
        None,
        notify(f"Graph type changed to {type}", "success"),
    )


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("vertex-type-select", "value"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    State("selected-edges", "data"),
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
    return graph.to_dict(), mapped_selected, mapped_edges, notify(message, "success")


# Selection
@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Input("topology-graph-view", "clickInfo"),
    State("select-multiple", "data"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    State("selected-edges", "data"),
    State("vertex-type-select", "value"),
    prevent_initial_call=True,
)
def select_graph(
    info,
    select_multiple,
    graph_data,
    selected_vertices,
    selected_edges,
    selected_type,
):
    if not info or "representationId" not in info:
        raise PreventUpdate

    multiple = select_multiple
    # Selecting multiple keeps the selection of the other kind of object
    other = no_update if multiple else None

    point = np.array(info["worldPosition"])
    graph = TopologyGraph.from_dict(graph_data)
    vertex_ids, vertex_positions, _, _ = graph.get_vertex_info()

    if info["representationId"] in ("vertices-rep", "highlight-vertex-rep"):
        # Select index of the vertex closest to the mouse click position
        vertex_id = int(closest_vertex(point, vertex_ids, vertex_positions))
        vertex = graph.get_vertex(vertex_id)
        x, y, z = vertex.position

        if selected_vertices:
            if vertex_id in selected_vertices:
                # Deselect
                selected_vertices.remove(vertex_id)
                return (no_update, selected_vertices or None, other, no_update, None)

            if multiple:
                selected_vertices.append(vertex_id)
                if selected_type == vertex.type:
                    type = selected_type
                else:
                    type = None
                return (
                    no_update,
                    selected_vertices,
                    other,
                    # notify(
                    #     f"Vertex {vertex_id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
                    #     "info",
                    # ),
                    no_update,
                    type,
                )

            if len(selected_vertices) == 1:
                # Create new edge if only one other vertex is selected
                graph.add_edge(selected_vertices[0], vertex_id)
                id_map = graph.canonical_id_map()
                mapped_selected = [id_map[selected_vertices[0]], id_map[vertex_id]]
                return (
                    graph.to_dict(),
                    None,
                    [sorted(mapped_selected)],
                    notify(
                        f"Vertex {mapped_selected[1]}: ({x:.2f}, {y:.2f}, {z:.2f})\nAdded a new edge between vertex {mapped_selected[0]} and vertex {mapped_selected[1]}",
                        "success",
                    ),
                    None,
                )

        # No selected vertices or select new vertex (not selecting multiple)
        return (
            no_update,
            [vertex_id],
            other,
            # notify(
            #     f"Vertex {vertex_id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
            #     "info",
            # ),
            no_update,
            vertex.type,
        )
    if info["representationId"] in ("edges-rep", "highlight-edge-rep"):
        edge_vertex_ids, _ = graph.get_edge_info()
        vertex1_id, vertex2_id = sorted(
            int(vertex_id)
            for vertex_id in closest_edge(
                point, vertex_ids, vertex_positions, edge_vertex_ids
            )
        )
        selected_edge = [vertex1_id, vertex2_id]
        if selected_edges is not None and selected_edge in selected_edges:
            # Deselect
            selected_edges.remove(selected_edge)
            return no_update, other, selected_edges or None, no_update, other
        num_connections = graph.get_edge(
            vertex1_id, vertex2_id
        ).num_connections
        return (
            no_update,
            other,
            (selected_edges or []) + [selected_edge]
            if multiple
            else [selected_edge],
            # notify(
            #     f"Edge between vertex {vertex1_id} and vertex {vertex2_id} with {num_connections} connection(s)",
            #     "info",
            # ),
            no_update,
            other,
        )

    raise PreventUpdate


@callback(
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edges", "data", allow_duplicate=True),
    Input("select-all-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def select_all(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    vertex_ids, _, _, _ = graph.get_vertex_info()
    edges, _ = graph.get_edge_info()
    return vertex_ids, edges

@callback(
    Output("select-multiple", "data", allow_duplicate=True),
    Input("enable-select-multiple-button", "n_clicks"),
    prevent_initial_call=True,
)
def enable_select_multiple(n_clicks):
    return True


@callback(
    Output("select-multiple", "data", allow_duplicate=True),
    Input("disable-select-multiple-button", "n_clicks"),
    prevent_initial_call=True,
)
def disable_select_multiple(n_clicks):
    return False


@callback(
    Output("enable-select-multiple-button", "disabled"),
    Output("disable-select-multiple-button", "disabled"),
    Input("select-multiple", "data"),
)
def select_multiple_buttons(select_multiple):
    if select_multiple:
        return True, False
    return False, True


@callback(
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edges", "data", allow_duplicate=True),
    Output("selected-atoms", "data", allow_duplicate=True),
    Output("selected-bonds", "data", allow_duplicate=True),
    Input("deselect-button", "n_clicks"),
    prevent_initial_call=True,
)
def deselect(n_clicks):
    return None, None, None, None


@callback(
    Output("deselect-button", "disabled"),
    Input("selected-vertices", "data"),
    Input("selected-edges", "data"),
    Input("selected-atoms", "data"),
    Input("selected-bonds", "data"),
)
def enable_deselect_button(
    selected_vertices, selected_edges, selected_atoms, selected_bonds
):
    if selected_vertices or selected_edges or selected_atoms or selected_bonds:
        return False
    return True

# Hover
@callback(
    Output("topology-graph-tooltip", "label"),
    Output("topology-graph-tooltip", "disabled"),
    Input("topology-graph-view", "hoverInfo"),
    State("graph", "data"),
)
def hover_graph(info, graph_data):
    if not info or "representationId" not in info:
        return "", True

    point = np.array(info["worldPosition"])
    graph = TopologyGraph.from_dict(graph_data)
    vertex_ids, vertex_positions, _, _ = graph.get_vertex_info()

    if info["representationId"] in ("vertices-rep", "highlight-vertex-rep"):
        # Select index of the vertex closest to the mouse click position
        vertex_id = int(closest_vertex(point, vertex_ids, vertex_positions))
        vertex = graph.get_vertex(vertex_id)
        x, y, z = vertex.position
        return (
            f"Vertex {vertex_id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
            False
        )

    if info["representationId"] in ("edges-rep", "highlight-edge-rep"):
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


# Editing
@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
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
    id_map = graph.canonical_id_map()
    mapped_selected = id_map[vertex.id]
    return (
        graph.to_dict(),
        [mapped_selected],
        notify(
            f"Added vertex {mapped_selected}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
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
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Input("delete-button", "n_clicks"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    State("selected-edges", "data"),
    prevent_initial_call=True,
)
def delete(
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
        notify("\n".join(message), "success"),
        None,
    )


@callback(
    Output("delete-button", "disabled"),
    Input("selected-vertices", "data"),
    Input("selected-edges", "data"),
)
def enable_delete(selected_vertices, selected_edges):
    if selected_vertices or selected_edges:
        return False
    return True


@callback(
    Output("add-vertex-tooltip", "disabled"),
    Output("delete-tooltip", "disabled"),
    Output("open-stk-tooltip", "disabled"),
    Input("add-vertex-button", "disabled"),
    Input("delete-button", "disabled"),
    Input("open-stk-button", "disabled"),
)
def enable_graph_tooltips(*disabled):
    return [not d for d in disabled]


@callback(
    Output("topology-graph-view", "interactorSettings"),
    Input("interaction-mode-control", "value"),
)
def update_interaction_mode(mode):
    if mode == "1":
        return navigate_interaction
    return manipulate_interaction


clientside_callback(
    ClientsideFunction(namespace="drag", function_name="set_drag_info"),
    Input("topology-graph-view", "id"),
    Input("interaction-mode-control", "value"),
    prevent_initial_call=True,
)


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("drag-origin", "data"),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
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

    if not drag["dragging"]:
        # Only notify once the drag ends
        notification = notify("\n".join(message), "success")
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
    Output("vertex-colors-modal", "opened", allow_duplicate=True),
    Output("vertex-colors-selector", "children", allow_duplicate=True),
    Input("vertex-colors-modal-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def open_color_modal(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return True, vertex_color_selector(graph)


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input({"type": "vertex-color-input", "vertex_type": ALL}, "value"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def change_vertex_color(values, graph_data):
    # Only the input that changed is applied to the graph
    if not isinstance(ctx.triggered_id, dict):
        raise PreventUpdate
    vertex_type = ctx.triggered_id["vertex_type"]
    value = ctx.triggered[0]["value"] or ""
    try:
        # ColorInput uses format="rgb", e.g. "rgb(200, 0, 0)"
        color = [
            int(c)
            for c in value.removeprefix("rgb(").removesuffix(")").split(",")
        ]
    except ValueError:
        raise PreventUpdate
    if len(color) != 3 or graph_data["vertex_type_colors"].get(vertex_type) == color:
        raise PreventUpdate
    graph_patch = Patch()
    graph_patch["vertex_type_colors"][vertex_type] = color
    r, g, b = color
    return graph_patch, notify(
        f"Changed {vertex_type} color to rgb({r}, {g}, {b})", "success"
    )


# Rendering
@callback(
    Output("edges-mesh", "state"),
    Output("vertices-mesh", "state"),
    Output("topology-graph-loading-overlay", "visible"),
    Input("graph", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
    Input("topology-graph-view-settled", "data"),
)
def render_graph(graph_data, tube_radius, sphere_radius, vtk_settled):
    graph = TopologyGraph.from_dict(graph_data)
    return (
        edges_mesh_state(graph, tube_radius),
        vertices_mesh_state(graph, sphere_radius),
        False,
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
    Input("selected-edges", "data"),
    Input("tube-radius", "data"),
    Input("graph", "data"),
)
def render_selected_edges(selected_edges, tube_radius, graph_data):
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
        ),
        {"visibility": True},
    )


@callback(
     Output("topology-graph-view", "triggerResetCamera"),
     Input("edges-mesh", "state"),
     Input("vertices-mesh", "state"),
     State("drag-info", "data"),
     prevent_initial_call=True,
)
def reset_graph_camera_rendered(edges_mesh_state, vertices_mesh_state, drag):
    if drag and drag["dragging"]:
        return no_update
    return time.time()


@callback(
     Output("topology-graph-card", "data-status"),
     Input("edges-mesh", "state"),
     Input("vertices-mesh", "state"),
)
def set_graph_card_color(edges_mesh_state, vertices_mesh_state):
    if edges_mesh_state == EMPTY_MESH_STATE and vertices_mesh_state == EMPTY_COLORED_MESH_STATE:
        return "danger"
    return "primary"


# stk code
@callback(
    Output("stk-code-modal", "opened"),
    Input("stk-code-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_stk_code_modal(n_clicks):
    return True


@callback(
    Output("stk-code-highlight", "code"),
    Input("graph", "data"),
)
def generate_stk_code(graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return graph.to_code_block()


@callback(
    Output("download-stk-code", "data"),
    Input("export-stk-code-button", "n_clicks"),
    State("stk-code-highlight", "code"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def export_stk_code(n_clicks, stk_code, graph_data):
    return dict(
        content=stk_code,
        filename=f"{graph_data['name']}_code.py",
    )


@callback(
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("download-stk-code", "data"),
    prevent_initial_call=True,
)
def export_stk_code_message(export_data):
    return notify(
        f"Exported topology graph stk code to file {export_data['filename']}",
        "success",
    )


# Clean up
@callback(
    Output("graph", "data"),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("clean-up-layout-button", "n_clicks"),
    Input("clean-up-popover", "opened"),
    State("graph", "data"),
    State("clean-up-scale-input", "value"),
    prevent_initial_call=True,
)
def clean_up_layout(n_clicks, opened, graph_data, scale):
    if (ctx.triggered_id == "clean-up-popover" and not opened) or ctx.triggered_id == "clean-up-layout-button":
        graph = TopologyGraph.from_dict(graph_data)
        scale = scale if scale else 1
        graph.clean_up_layout(scale=scale)
        return graph.to_dict(), notify(f"Cleaned graph with scale {scale:.2f}", "success")
    raise PreventUpdate


# Open stk graph
@callback(
    Output("stk-graph-modal", "opened", allow_duplicate=True),
    Input("open-from-stk-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_stk_graph_modal(n_clicks):
    return True


@callback(
    Output("stk-graph-select", "data"),
    Output("stk-graph-select", "value", allow_duplicate=True),
    Input("type-select", "value"),
    prevent_initial_call=True,
)
def set_stk_graph_select(type):
    return topology_graph_options(type), None


@callback(
    Output("stk-graph-code-highlight", "code"),
    Output("stk-graph-code-highlight", "styles"),
    Input("stk-graph-select", "value"),
    State("type-select", "value"),
)
def show_stk_graph_docs(stk_graph, type):
    if stk_graph:
        module = TOPOLOGY_GRAPHS[type][stk_graph]
        return module.__doc__, {}
    return "", {"display": "none"}


@callback(
    Output("open-stk-button", "disabled"),
    Input("stk-graph-select", "value"),
)
def enable_open_stk_button(stk_graph):
    return not stk_graph


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("stk-graph-modal", "opened", allow_duplicate=True),
    Output("stk-graph-select", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("open-stk-button", "n_clicks"),
    State("stk-graph-select", "value"),
    State("type-select", "value"),
    prevent_initial_call=True,
)
def open_stk_graph(n_clicks, stk_graph, type):
    module = TOPOLOGY_GRAPHS[type][stk_graph]
    graph = TopologyGraph.from_stk_code(stk_graph, type, module)
    return (
        graph.to_dict(),
        False,
        None,
        notify(f"Opened stk topology graph {stk_graph}", "success"),
    )
