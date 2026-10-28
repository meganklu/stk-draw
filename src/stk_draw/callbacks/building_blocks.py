"""
Building Blocks Callbacks
========================


Callbacks for editing and rendering the building blocks.

Sections: TODO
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

from stk_utils.stk_dict import mol_to_dict, mol_from_dict
from stk_utils.building_blocks import get_bb_data
from mesh_states.stk_molecule import (
    atoms_mesh_state,
    bonds_mesh_state,
)
from mesh_states.empty import EMPTY_MESH_STATE

@callback(
    Output("building-blocks-modal", "is_open", allow_duplicate=True),
    Input("edit-bbs-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_bb_modal(n_clicks):
    return True


@callback(
    Output("bb-select", "options"),
    Output("menu-bb-select", "options"),
    Input("building-blocks", "data"),
)
def change_bb_options(bb_data):
    if bb_data:
        return [bb["name"] for bb in bb_data], [bb["name"] for bb in bb_data]
    return [], []


@callback(
    Output("selected-bb", "data"),
    Output("bb-select", "value"),
    Output("menu-bb-select", "value"),
    Input("bb-select", "value"),
    Input("menu-bb-select", "value"),
    prevent_initial_call=True,
)
def sync_bb_select(modal_selected, menu_selected):
    selected = modal_selected if ctx.triggered_id == "bb-select" else menu_selected
    return selected, selected, selected


@callback(
    Output("bb-bonds-mesh", "state"),
    Output("bb-atoms-mesh", "state"),
    Input("selected-bb", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
    State("building-blocks", "data"),
)
def render_bb(bb_name, tube_radius, sphere_radius, bb_data):
    if bb_name:
        bb = mol_from_dict(get_bb_data(bb_data, bb_name)["mol"])
        return (
            bonds_mesh_state(bb, sphere_radius * 3, tube_radius * 3),
            atoms_mesh_state(bb, sphere_radius * 3),
        )
    return EMPTY_MESH_STATE, EMPTY_MESH_STATE

@callback(
    Output("building-block-view", "triggerResetCamera"),
    Input("bb-bonds-mesh", "state"),
    Input("bb-atoms-mesh", "state"),
    State("building-block-view", "triggerResetCamera"),
    prevent_initial_call=True,
)
def reset_bb_camera(bonds_state, atoms_state, n_resets):
    return n_resets + 1


@callback(
     Output("building-block-card", "color"),
     Input("bb-bonds-mesh", "state"),
     Input("bb-atoms-mesh", "state"),
)
def set_bb_card_color(bonds_mesh_state, atoms_mesh_state):
    if bonds_mesh_state == EMPTY_MESH_STATE and atoms_mesh_state == EMPTY_MESH_STATE:
        return "danger"
    return "primary"
