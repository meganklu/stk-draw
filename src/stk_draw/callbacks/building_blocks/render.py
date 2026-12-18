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
from stk_utils.building_blocks import SOURCE_FILE, bb_source
from stk_utils.stk_dict import (
    mol_from_dict,
    rdkit_mol_from_dict,
)
from mesh_states.stk_molecule import (
    atoms_mesh_state,
    bonds_mesh_state,
)
from mesh_states.empty import EMPTY_COLORED_MESH_STATE
from utils.rdkit_drawing import draw_image


@callback(
    Output("bb-bonds-mesh", "state"),
    Output("bb-atoms-mesh", "state"),
    Output("bb-view", "triggerResetCamera"),
    Output("bb-rendered-atomlite", "data"),
    Output("bb-loading-overlay", "visible"),
    Input("bb-selected", "data"),
    Input("mol-tube-radius", "data"),
    Input("mol-sphere-radius", "data"),
    Input("mol-show-hs", "data"),
    Input("color-mode-toggle", "computedColorScheme"),
    Input("bb-view-settled", "data"),
    Input("bbs", "data"),
    State("bb-rendered-atomlite", "data"),
)
def render_bb(selected_bb, tube_radius, sphere_radius, show_hs, color_mode, vtk_settled, bb_data, rendered_atomlite):
    bb_mol_data = bb_data[int(selected_bb)]["mol"] if selected_bb else ""
    bb_atomlite = bb_mol_data["atomlite"] if bb_mol_data else None
    # Renames and functional group saves don't change what is drawn
    if ctx.triggered_id == "bbs" and bb_atomlite == rendered_atomlite:
        raise PreventUpdate
    # Keep the camera when only the atom colors or shown hydrogens change
    keep_camera = ctx.triggered_id in ("color-mode-toggle", "mol-show-hs")
    reset = no_update if keep_camera else time.time()
    if bb_mol_data:
        bb = mol_from_dict(bb_mol_data)
        return (
            bonds_mesh_state(bb, sphere_radius, tube_radius, color_mode, show_hs),
            atoms_mesh_state(bb, sphere_radius, color_mode, show_hs),
            reset,
            bb_atomlite,
            False,
        )
    return EMPTY_COLORED_MESH_STATE, EMPTY_COLORED_MESH_STATE, reset, None, False


@callback(
     Output("bb-view-card", "data-status"),
     Input("bb-bonds-mesh", "state"),
     Input("bb-atoms-mesh", "state"),
)
def set_bb_card_color(bonds_mesh_state, atoms_mesh_state):
    if bonds_mesh_state == EMPTY_COLORED_MESH_STATE and atoms_mesh_state == EMPTY_COLORED_MESH_STATE:
        return "danger"
    return "primary"


@callback(
    Output("bb-image", "src"),
    Output("bb-image", "alt"),
    Output("bb-card", "className"),
    Input("bb-selected", "data"),
    Input("bbs", "data"),
    Input("color-mode-toggle", "computedColorScheme"),
)
def draw_bb(selected_bb, bb_data, color_mode):
    if selected_bb:
        bb = bb_data[int(selected_bb)]
        if bb["mol"]:
            src = draw_image(
                rdkit_mol_from_dict(bb["mol"]),
                500,
                300,
                color_mode,
                keep_geometry=bb_source(bb) == SOURCE_FILE,
            )
            return src, f"Drawing of building block {bb['name']}", "horizontal-card"
    return None, "", "horizontal-card no-image"


@callback(
     Output("bb-card", "data-status"),
     Input("bbs", "data"),
)
def set_bb_menu_card_color(bb_data):
    if bb_data:
        return "primary"
    return "danger"
