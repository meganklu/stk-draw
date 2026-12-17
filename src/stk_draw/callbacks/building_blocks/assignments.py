"""
Vertices Callbacks
===========================


Callbacks for assigning vertices to building blocks.

Assignments are stored on the graph's vertices (``"building_block"`` is the
building block's name), so they follow the vertices when the graph's vertex
ids are canonicalized.
"""

from dash import (
    callback,
    ctx,
    ALL,
    MATCH,
    Input,
    Output,
    State,
    no_update,
    Patch,
)
from dash.exceptions import PreventUpdate

from components.building_blocks.modals import (
    BB_IMAGE_HEIGHT,
    BB_IMAGE_WIDTH,
    bb_set_active_switches,
)
from stk_utils.building_blocks import SOURCE_FILE, bb_source
from stk_utils.stk_dict import rdkit_mol_from_dict
from utils.rdkit_drawing import draw_image
from components.common.notification import notify


@callback(
    Output("bb-set-active-modal-button", "disabled"),
    Input("bbs", "data"),
)
def enable_set_active_modal(bb_data):
    if bb_data:
        return False
    return True


@callback(
    Output("bb-set-active-modal", "opened"),
    Output("bb-set-active-modal", "children"),
    Input("bb-set-active-modal-button", "n_clicks"),
    State("bbs", "data"),
    State("graph", "data"),
    State("color-mode-toggle", "computedColorScheme"),
    prevent_initial_call=True,
)
def open_set_active_modal(n_clicks, bb_data, graph_data, color_mode):
    vertices = (graph_data or {}).get("vertices", [])
    direct_assigned = any(vertex.get("building_block") for vertex in vertices)
    images = []
    for bb in bb_data:
        rdkit_mol = rdkit_mol_from_dict(bb["mol"])
        images.append(
            draw_image(
                rdkit_mol,
                BB_IMAGE_WIDTH,
                BB_IMAGE_HEIGHT,
                color_mode,
                keep_geometry=bb_source(bb) == SOURCE_FILE,
            )
            if rdkit_mol is not None and rdkit_mol.GetNumAtoms()
            else None
        )
    return True, bb_set_active_switches(bb_data, images, direct_assigned)


@callback(
    Output({"type": "bb-set-active-card", "bb": MATCH}, "data-status"),
    Input({"type": "graph-set-active-switch", "bb": MATCH}, "checked"),
    prevent_initial_call=True,
)
def set_bb_active_card_color(checked):
    if checked:
        return "primary"
    return "default"


@callback(
    Output("bbs", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input({"type": "graph-set-active-switch", "bb": ALL}, "checked"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def bb_set_active(checked, bb_data):
    triggered = ctx.triggered_id
    if not triggered or not bb_data:
        raise PreventUpdate
    name = triggered["bb"]
    index = next((i for i, bb in enumerate(bb_data) if bb["name"] == name), None)
    if index is None:
        raise PreventUpdate
    active = ctx.triggered[0]["value"]
    if active is None or bool(active) == bb_data[index].get("active", True):
        raise PreventUpdate
    bb_patch = Patch()
    bb_patch[index]["active"] = bool(active)
    state = "active" if active else "inactive"
    return bb_patch, notify(f"Set building block {name} {state}", "success", duration=3000)


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("bb-assign-vertices-button", "n_clicks"),
    State("graph-selected-vertices", "data"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def bb_assign_vertices(n_clicks, selected_vertices, selected_bb, bb_data, graph_data):
    if not selected_bb or not selected_vertices:
        raise PreventUpdate
    name = bb_data[int(selected_bb)]["name"]
    selected = set(selected_vertices)
    graph_patch = Patch()
    # Building block name -> vertices moved from it
    moved = {}
    for i, vertex in enumerate(graph_data["vertices"]):
        if vertex["id"] not in selected:
            continue
        # A vertex has one building block, so this also removes it from
        # the building block it was assigned to before
        previous = vertex.get("building_block")
        if previous and previous != name:
            moved.setdefault(previous, []).append(vertex["id"])
        graph_patch["vertices"][i]["building_block"] = name
    message = f"Assigned vertices {sorted(selected)} to building block {name}"
    for previous, ids in moved.items():
        message += f"\nRemoved vertices {ids} from building block {previous}"
    return graph_patch, notify(message, "success", duration=3000)


@callback(
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("bb-show-vertices-button", "n_clicks"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def bb_show_assigned_vertices(n_clicks, selected_bb, bb_data, graph_data):
    if not selected_bb:
        raise PreventUpdate
    name = bb_data[int(selected_bb)]["name"]
    vertices = [
        vertex["id"]
        for vertex in graph_data["vertices"]
        if vertex.get("building_block") == name
    ]
    if not vertices:
        return None, notify(f"No vertices assigned to building block {name}", "info", duration=4000)
    return (
        vertices,
        notify(f"Highlighted assigned vertices {vertices} for building block {name}", "info", duration=4000),
    )


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("bb-remove-assignment-button", "n_clicks"),
    State("graph-selected-vertices", "data"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def bb_remove_assignment(n_clicks, selected_vertices, graph_data):
    if not selected_vertices:
        raise PreventUpdate
    selected = set(selected_vertices)
    graph_patch = Patch()
    # Building block name -> vertices removed from it
    removed = {}
    for i, vertex in enumerate(graph_data["vertices"]):
        if vertex["id"] not in selected:
            continue
        previous = vertex.get("building_block")
        if previous:
            removed.setdefault(previous, []).append(vertex["id"])
            graph_patch["vertices"][i]["building_block"] = None
    if not removed:
        return no_update, notify(
            f"Vertices {sorted(selected)} are not assigned to a building block",
            "info",
            duration=4000,
        )
    message = "\n".join(
        f"Removed vertices {ids} from building block {name}"
        for name, ids in removed.items()
    )
    return graph_patch, notify(message, "success", duration=3000)


@callback(
    Output("bb-assign-vertices-button", "disabled"),
    Output("bb-assign-vertices-tooltip", "label"),
    Input("bb-selected", "data"),
    Input("graph-selected-vertices", "data"),
)
def enable_bb_assign_vertices_button(selected_bb, selected_vertices):
    if selected_bb and selected_vertices:
        return False, no_update
    if selected_bb and not selected_vertices:
        return True, "Select vertices to assign"
    if not selected_bb and selected_vertices:
        return True, "Select building block to assign"
    return True, "Select building block and vertices to assign"


@callback(
    Output("bb-show-vertices-button", "disabled"),
    Input("bb-selected", "data"),
)
def enable_bb_show_vertices_button(selected_bb):
    return not selected_bb


@callback(
    Output("bb-remove-assignment-button", "disabled"),
    Input("graph-selected-vertices", "data"),
)
def enable_bb_remove_assignment_button(selected_vertices):
    return not selected_vertices


@callback(
    Output("bb-assign-vertices-tooltip", "disabled"),
    Output("bb-show-vertices-tooltip", "disabled"),
    Output("bb-remove-assignment-tooltip", "disabled"),
    Input("bb-assign-vertices-button", "disabled"),
    Input("bb-show-vertices-button", "disabled"),
    Input("bb-remove-assignment-button", "disabled"),
)
def enable_bb_vertices_tooltips(*disabled):
    return [not d for d in disabled]
