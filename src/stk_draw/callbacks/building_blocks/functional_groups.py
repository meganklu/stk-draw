"""
Functional Groups Callbacks
===========================


Callbacks for editing, selecting and highlighting the functional groups
of building blocks.
"""

from dash import (
    callback,
    ctx,
    Input,
    Output,
    State,
    no_update,
    Patch,
    ALL,
)
from dash.exceptions import PreventUpdate
from stk_utils.stk_dict import mol_from_dict
from mesh_states.selection import highlight_spheres_mesh_state
from components.common.notification import notify


def fg_options(fgs):
    """Options for the functional group select, labelled by functional group."""
    if fgs:
        return [{"label": str(fg), "value": str(i)} for i, fg in enumerate(fgs)]
    return []


def selected_bb_fgs(bb_data, selected_bb):
    """The functional groups of the selected building block."""
    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            return bb_mol_data["functional_groups"] or []
    return []


def save_new_fgs(bb_data, selected_bb, new_fgs, description):
    """
    Return `(bb_patch, fg_options, selected_fg, notification)` for adding
    `new_fgs` to the selected building block.
    """
    i = int(selected_bb)
    name = bb_data[i]["name"]
    if not new_fgs:
        return no_update, no_update, no_update, notify(
            f"No {description} functional groups found in building block {name}", "warning"
        )
    fgs = bb_data[i]["mol"]["functional_groups"] or []
    all_fgs = fgs + new_fgs
    bb_patch = Patch()
    bb_patch[i]["mol"]["functional_groups"] = all_fgs
    count = len(new_fgs)
    # Select the first of the new fgs
    return bb_patch, fg_options(all_fgs), str(len(fgs)), notify(
        f"Added {count} {description} functional group{'s' if count > 1 else ''} to building block {name}",
        "success",
    )


@callback(
    Output("fg-select", "data"),
    Input("building-blocks", "data"),
    Input("selected-bb", "data"),
)
def change_fg_options(bb_data, selected_bb):
    return fg_options(selected_bb_fgs(bb_data, selected_bb))


@callback(
    Output("select-fg-dropdown", "disabled"),
    Output("select-fg-dropdown-button", "disabled"),
    Output("edit-fg-button", "disabled"),
    Output("delete-fg-button", "disabled"),
    Input("fg-select", "value"),
)
def enable_edit_fg_buttons(selected):
    if selected:
        return False, False, False, False
    return True, True, True, True


@callback(
    Output("select-fg-tooltip", "disabled"),
    Output("edit-fg-tooltip", "disabled"),
    Output("delete-fg-tooltip", "disabled"),
    Output("add-fg-factory-save-tooltip", "disabled"),
    Output("add-single-atom-fg-save-tooltip", "disabled"),
    Input("select-fg-dropdown", "disabled"),
    Input("edit-fg-button", "disabled"),
    Input("delete-fg-button", "disabled"),
    Input("add-fg-factory-save-button", "disabled"),
    Input("add-single-atom-fg-save-button", "disabled"),
)
def enable_fg_tooltips(*disabled):
    return [not d for d in disabled]


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("delete-fg-button", "n_clicks"),
    State("fg-select", "value"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def delete_fg(n_clicks, selected, selected_bb, bb_data):
    if not selected or not selected_bb:
        raise PreventUpdate
    i = int(selected_bb)
    bb_patch = Patch()
    del bb_patch[i]["mol"]["functional_groups"][int(selected)]
    return bb_patch, None, notify(
        f"Deleted functional group {selected} from building block {bb_data[i]['name']}",
        "success",
    )


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("selected-bb", "data"),
    Input("fg-select", "value"),
    Input("bb-tabs", "value"),
    prevent_initial_call=True,
)
def reset_selected_atoms(selected_bb, selected_fg, tab):
    return None


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input({"type": "select-fg-atoms-button", "key": ALL}, "n_clicks"),
    State("fg-select", "value"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def select_fg_atoms(n_clicks, selected, selected_bb, bb_data):
    if not selected or not any(n_clicks):
        raise PreventUpdate
    # "atoms", "bonders", "deleters" or "placers"
    key = ctx.triggered_id["key"]
    return selected_bb_fgs(bb_data, selected_bb)[int(selected)][key]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("deselect-fg-atoms-button", "n_clicks"),
    prevent_initial_call=True,
)
def deselect_fg_atoms(n_clicks):
    return None


@callback(
    Output("deselect-fg-atoms-button", "disabled"),
    Input("selected-bb-atoms", "data"),
)
def enable_deselect_fg_atoms(selected):
    if selected:
        return False
    return True


@callback(
    Output("bb-highlight-atom-mesh", "state"),
    Output("bb-highlight-atom-rep", "actor"),
    Input("selected-bb-atoms", "data"),
    Input("sphere-radius", "data"),
    Input("selected-bb", "data"),
    Input("building-blocks", "data"),
    Input("bb-tabs", "value"),
)
def render_fg_bb_selected_atoms(selected_atoms, sphere_radius, selected_bb, bb_data, tab):
    # Only highlight on the edit functional groups tab (the view is shared)
    if "selected-bb.data" in ctx.triggered_prop_ids or tab != "edit-fg":
        return no_update, {"visibility": False}
    if selected_atoms and selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            bb = mol_from_dict(bb_mol_data)
            all_positions = bb.get_position_matrix()
            if any(id >= len(all_positions) for id in selected_atoms):
                return no_update, {"visibility": False}
            positions = [all_positions[id] for id in selected_atoms]
            return (
                highlight_spheres_mesh_state(positions, sphere_radius * 3),
                {"visibility": True},
            )
    return no_update, {"visibility": False}
