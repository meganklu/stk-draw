"""
Functional Groups Callbacks
========================


Callbacks for editing and rendering the functional groups of building blocks.

Sections: TODO
"""


from dash import (
    callback,
    ctx,
    Input,
    Output,
    State,
    no_update,
    Patch,
)
from dash.exceptions import PreventUpdate
import time

from stk_utils.stk_dict import mol_from_dict
from stk_utils.building_blocks import get_bb_data
from mesh_states.stk_molecule import (
    atoms_mesh_state,
    bonds_mesh_state,
)
from mesh_states.selection import highlight_spheres_mesh_state
from mesh_states.empty import EMPTY_COLORED_MESH_STATE


@callback(
    Output("fg-bonds-mesh", "state"),
    Output("fg-atoms-mesh", "state"),
    Output("functional-group-view", "triggerResetCamera"),
    Input("selected-bb", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
    Input("building-blocks", "data"),
    Input("color-mode-switch", "value"),
)
def render_fg_bb(selected_bb, tube_radius, sphere_radius, bb_data, color_mode_switch):
    # Keep the camera when only the atom colors change
    reset = no_update if ctx.triggered_id == "color-mode-switch" else time.time()
    if selected_bb:
        bb_mol_data = get_bb_data(bb_data, selected_bb)["mol"]
        if bb_mol_data:
            bb = mol_from_dict(bb_mol_data)
            return (
                bonds_mesh_state(bb, sphere_radius * 3, tube_radius * 3, color_mode_switch),
                atoms_mesh_state(bb, sphere_radius * 3, color_mode_switch),
                reset,
            )
    return EMPTY_COLORED_MESH_STATE, EMPTY_COLORED_MESH_STATE, reset


@callback(
    Output("fg-highlight-atom-mesh", "state"),
    Output("fg-highlight-atom-rep", "actor"),
    Input("selected-bb-atoms", "data"),
    Input("sphere-radius", "data"),
    Input("selected-bb", "data"),
    Input("building-blocks", "data"),
)
def render_fg_bb_selected_atoms(selected_atoms, sphere_radius, selected_bb, bb_data):
    if selected_atoms and selected_bb:
        bb_mol_data = get_bb_data(bb_data, selected_bb)["mol"]
        if bb_mol_data:
            bb = mol_from_dict(bb_mol_data)
            all_positions = bb.get_position_matrix()
            positions = []
            for id in selected_atoms:
                positions.append(all_positions[id])
            return (
                highlight_spheres_mesh_state(positions, sphere_radius * 3),
                {"visibility": True},
            )
    return no_update, {"visibility": False}


@callback(
    Output("edit-fg-modal", "is_open", allow_duplicate=True),
    Input("edit-fgs-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_edit_fg_modal(n_clicks):
    return True


@callback(
    Output("selected-bb-fgs", "data", allow_duplicate=True),
    Input("building-blocks", "data"),
    Input("selected-bb", "data"),
    prevent_initial_call=True,
)
def set_selected_bb_fgs(bb_data, selected_bb):
    if selected_bb:
        bb_mol_data = get_bb_data(bb_data, selected_bb)["mol"]
        if bb_mol_data:
            return bb_mol_data["functional_groups"]
    return []

@callback(
    Output("fg-select", "options"),
    Input("selected-bb-fgs", "data"),
)
def change_fg_options(fgs):
    if fgs:
        return [{"label": str(fg), "value": str(i)} for i, fg in enumerate(fgs)]
    return []


@callback(
    Output("select-fg-dropdown", "disabled"),
    Output("edit-fg-button", "disabled"),
    Output("delete-fg-button", "disabled"),
    Input("fg-select", "value"),
)
def enable_edit_fg_buttons(selected):
    if selected:
        return False, False, False
    return True, True, True


@callback(
    Output("select-fg-tooltip", "style"),
    Output("edit-fg-tooltip", "style"),
    Output("delete-fg-tooltip", "style"),
    Input("select-fg-dropdown", "disabled"),
    Input("edit-fg-button", "disabled"),
    Input("delete-fg-button", "disabled"),
)
def enable_edit_fg_tooltips(*disabled):
    return [{} if d else {"display": "none"} for d in disabled]


@callback(
    Output("selected-bb-fgs", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Input("delete-fg-button", "n_clicks"),
    State("fg-select", "value"),
    prevent_initial_call=True,
)
def delete_fg(n_clicks, selected):
    fg_patch = Patch()
    del fg_patch[int(selected)]
    return fg_patch, ""


@callback(
    Output("selected-bb-fgs", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Input("reset-edit-fg-button", "n_clicks"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def reset_edit_fg_modal(n_clicks, selected_bb, bb_data):
    if selected_bb:
        bb_mol_data = get_bb_data(bb_data, selected_bb)["mol"]
        if bb_mol_data:
            return bb_mol_data["functional_groups"], ""
    return [], ""


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Input("save-edit-fg-button", "n_clicks"),
    State("selected-bb-fgs", "data"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def save_fgs(n_clicks, fgs, selected_bb, bb_data):
    if not selected_bb:
        raise PreventUpdate
    names = [bb["name"] for bb in bb_data]
    i = names.index(selected_bb)
    if not bb_data[i]["mol"]:
        raise PreventUpdate  # no molecule to store functional groups on

    bb_patch = Patch()
    bb_patch[i]["mol"]["functional_groups"] = fgs or []
    return bb_patch


@callback(
    Output("save-edit-fg-button", "n_clicks"),
    Input("edit-fg-modal", "is_open"),
    State("save-edit-fg-button", "n_clicks"),
)
def save_edit_fg_on_exit(is_open, n_clicks):
    if is_open:
        return no_update
    return n_clicks + 1


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("select-fg-atoms-button", "n_clicks"),
    State("fg-select", "value"),
    State("selected-bb-fgs", "data"),
    prevent_initial_call=True,
)
def select_fg_atoms(n_clicks, selected, fgs):
    return fgs[int(selected)]["atoms"]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("select-fg-bonders-button", "n_clicks"),
    State("fg-select", "value"),
    State("selected-bb-fgs", "data"),
    prevent_initial_call=True,
)
def select_fg_bonders(n_clicks, selected, fgs):
    return fgs[int(selected)]["bonders"]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("select-fg-deleters-button", "n_clicks"),
    State("fg-select", "value"),
    State("selected-bb-fgs", "data"),
    prevent_initial_call=True,
)
def select_fg_deleters(n_clicks, selected, fgs):
    return fgs[int(selected)]["deleters"]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("select-fg-placers-button", "n_clicks"),
    State("fg-select", "value"),
    State("selected-bb-fgs", "data"),
    prevent_initial_call=True,
)
def select_fg_placers(n_clicks, selected, fgs):
    return fgs[int(selected)]["placers"]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("deselect-fg-atoms-button", "n_clicks"),
    prevent_initial_call=True,
)
def select_fg_placers(n_clicks):
    return None


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("fg-select", "value"),
    prevent_initial_call=True,
)
def deselect_fg_atoms(selected):
    return None
