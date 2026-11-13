"""
Building Block Rendering Callbacks
==================================


Callbacks for rendering the building block view and image.
"""

from dash import (
    callback,
    ctx,
    Input,
    Output,
    State,
    no_update,
)
from dash.exceptions import PreventUpdate
import time
from stk_utils.stk_dict import (
    mol_from_dict,
    rdkit_mol_from_dict,
)
from mesh_states.stk_molecule import (
    atoms_mesh_state,
    bonds_mesh_state,
)
from mesh_states.empty import EMPTY_COLORED_MESH_STATE
from utils.rdkit_drawing import draw_png


@callback(
    Output("bb-bonds-mesh", "state"),
    Output("bb-atoms-mesh", "state"),
    Output("building-block-view", "triggerResetCamera"),
    Output("rendered-bb-atomlite", "data"),
    Output("building-block-loading-overlay", "visible"),
    Input("selected-bb", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
    Input("color-mode-toggle", "computedColorScheme"),
    Input("building-block-view-settled", "data"),
    Input("building-blocks", "data"),
    State("rendered-bb-atomlite", "data"),
)
def render_bb(selected_bb, tube_radius, sphere_radius, color_mode, vtk_settled, bb_data, rendered_atomlite):
    bb_mol_data = bb_data[int(selected_bb)]["mol"] if selected_bb else ""
    bb_atomlite = bb_mol_data["atomlite"] if bb_mol_data else None
    # Renames and functional group saves don't change what is drawn
    if ctx.triggered_id == "building-blocks" and bb_atomlite == rendered_atomlite:
        raise PreventUpdate
    # Keep the camera when only the atom colors change
    reset = no_update if ctx.triggered_id == "color-mode-toggle" else time.time()
    if bb_mol_data:
        bb = mol_from_dict(bb_mol_data)
        return (
            bonds_mesh_state(bb, sphere_radius * 3, tube_radius * 3, color_mode),
            atoms_mesh_state(bb, sphere_radius * 3, color_mode),
            reset,
            bb_atomlite,
            False,
        )
    return EMPTY_COLORED_MESH_STATE, EMPTY_COLORED_MESH_STATE, reset, None, False


@callback(
     Output("building-block-card", "data-status"),
     Input("bb-bonds-mesh", "state"),
     Input("bb-atoms-mesh", "state"),
)
def set_bb_card_color(bonds_mesh_state, atoms_mesh_state):
    if bonds_mesh_state == EMPTY_COLORED_MESH_STATE and atoms_mesh_state == EMPTY_COLORED_MESH_STATE:
        return "danger"
    return "primary"


@callback(
    Output("bb-image", "src"),
    Output("bb-menu-card", "className"),
    Input("selected-bb", "data"),
    Input("building-blocks", "data"),
    Input("color-mode-toggle", "computedColorScheme"),
)
def draw_bb(selected_bb, bb_data, color_mode):
    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            src = draw_png(rdkit_mol_from_dict(bb_mol_data), 500, 300, color_mode)
            return src, "horizontal-card"
    return "", "horizontal-card no-image"


@callback(
     Output("bb-menu-card", "data-status"),
     Input("building-blocks", "data"),
)
def set_bb_menu_card_color(bb_data):
    if bb_data:
        return "primary"
    return "danger"
