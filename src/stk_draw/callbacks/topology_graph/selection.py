"""
Topology Graph Selection Callbacks
==================================


Callbacks for selecting vertices and edges.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    no_update,
)
from dash.exceptions import PreventUpdate
from topology_graph.topology_graph import TopologyGraph
from utils.graph_selection import (
    closest_vertex,
    closest_edge,
)
from stk_utils.building_blocks import bb_index_from_name
from components.common.icons import iconify_icon
from components.common.notification import notify
from settings.hotkeys import hotkey_kbd
import numpy as np


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("graph-vertex-type-select", "value", allow_duplicate=True),
    Output("bb-selected", "data", allow_duplicate=True),
    Input("graph-view", "clickInfo"),
    State("graph-select-multiple", "data"),
    State("graph", "data"),
    State("graph-selected-vertices", "data"),
    State("graph-selected-edges", "data"),
    State("graph-vertex-type-select", "value"),
    State("bbs", "data"),
    State("bb-selected", "data"),
    prevent_initial_call=True,
)
def select_graph(
    info,
    select_multiple,
    graph_data,
    selected_vertices,
    selected_edges,
    selected_type,
    bb_data,
    selected_bb,
):
    if not info or "representationId" not in info:
        raise PreventUpdate

    multiple = select_multiple
    # Selecting multiple keeps the selection of the other kind of object
    other = no_update if multiple else None

    point = np.array(info["worldPosition"])
    graph = TopologyGraph.from_dict(graph_data)
    vertex_ids, vertex_positions, _, _ = graph.get_vertex_info()

    if info["representationId"] in ("graph-vertices-rep", "graph-highlight-vertices-rep"):
        # Select index of the vertex closest to the mouse click position
        vertex_id = int(closest_vertex(point, vertex_ids, vertex_positions))
        vertex = graph.get_vertex(vertex_id)
        x, y, z = vertex.position

        if selected_vertices:
            if vertex_id in selected_vertices:
                # Deselect
                selected_vertices.remove(vertex_id)
                return (no_update, selected_vertices or None, other, no_update, None, None)

            if multiple:
                selected_vertices.append(vertex_id)
                if selected_type == vertex.type:
                    type = selected_type
                else:
                    type = None
                if bb_index_from_name(bb_data, vertex.building_block) == selected_bb:
                    bb = selected_bb
                else:
                    bb = None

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
                    bb,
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
                        duration=3000,
                    ),
                    None,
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
            bb_index_from_name(bb_data, vertex.building_block),
        )
    if info["representationId"] in ("graph-edges-rep", "graph-highlight-edges-rep"):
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
            return no_update, other, selected_edges or None, no_update, other, other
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
            other,
        )

    raise PreventUpdate


@callback(
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Input("graph-select-all-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def select_all(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    vertex_ids, _, _, _ = graph.get_vertex_info()
    edges, _ = graph.get_edge_info()
    return vertex_ids, edges


@callback(
    Output("graph-select-multiple", "data", allow_duplicate=True),
    Input("graph-select-multiple-button", "n_clicks"),
    State("graph-select-multiple", "data"),
    prevent_initial_call=True,
)
def toggle_select_multiple(n_clicks, select_multiple):
    return not select_multiple


@callback(
    Output("graph-select-multiple-button", "children"),
    Output("graph-select-multiple-button", "variant"),
    Output("graph-select-multiple-button", "aria-pressed"),
    Output("graph-select-multiple-tooltip", "label"),
    Input("graph-select-multiple", "data"),
)
def show_select_multiple(select_multiple):
    """The button shows whether select multiple is on (also while Shift is
    held), and its tooltip what clicking it does."""
    if select_multiple:
        icon = iconify_icon("tabler:layers-subtract")
        label = "Disable select multiple"
    else:
        icon = iconify_icon("tabler:layers-off")
        label = ["Enable select multiple ", hotkey_kbd("graph-select-multiple")]
    return (
        icon,
        "filled" if select_multiple else "subtle",
        "true" if select_multiple else "false",
        label,
    )


@callback(
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Output("mol-selected-atoms", "data", allow_duplicate=True),
    Output("mol-selected-bonds", "data", allow_duplicate=True),
    Input("graph-deselect-button", "n_clicks"),
    prevent_initial_call=True,
)
def deselect(n_clicks):
    return None, None, None, None


@callback(
    Output("graph-deselect-button", "disabled"),
    Input("graph-selected-vertices", "data"),
    Input("graph-selected-edges", "data"),
    Input("mol-selected-atoms", "data"),
    Input("mol-selected-bonds", "data"),
)
def enable_deselect_button(
    selected_vertices, selected_edges, selected_atoms, selected_bonds
):
    if selected_vertices or selected_edges or selected_atoms or selected_bonds:
        return False
    return True
