"""
Building Blocks Callbacks
========================


Callbacks for editing and rendering the building blocks.

Sections: TODO
    - Open and close modal
"""

# Open and close modal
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

from stk_utils.stk_dict import mol_to_dict, mol_from_dict
from stk_utils.building_blocks import get_bb_data
from mesh_states.stk_molecule import (
    atoms_mesh_state,
    bonds_mesh_state,
)
from mesh_states.empty import EMPTY_MESH_STATE

@callback(
    Output("building-blocks-modal", "is_open", allow_duplicate=True),
    Output("bb-select", "options"),
    Output("bb-select", "value"),
    Input("open-bb-window-button", "n_clicks"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def open_bb_modal(n_clicks, bb_data):
    options = [
        {"label": bb["name"], "value": bb["name"]}
        for bb in bb_data
    ]
    options.append({"label": "Add building block", "value": "", "disabled": True})
    if bb_data:
        return (
            True,
            options,
            bb_data[0]["name"],
        )
    return True, no_update, no_update

@callback(
    Output("bb-bonds-mesh", "state"),
    Output("bb-atoms-mesh", "state"),
    Input("bb-select", "value"),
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
