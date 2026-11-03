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
import base64
import time
from rdkit.Chem import AllChem, Draw

from settings.atom_colors import get_rdkit_atom_palette

from stk_utils.stk_dict import (
    mol_to_dict,
    mol_from_dict,
    smiles_to_mol,
    smiles_from_dict,
    rdkit_mol_from_dict,
)
from stk_utils.building_blocks import get_bb_data, unique_bb_name
from mesh_states.stk_molecule import (
    atoms_mesh_state,
    bonds_mesh_state,
)
from mesh_states.empty import EMPTY_COLORED_MESH_STATE

@callback(
    Output("building-blocks-modal", "is_open", allow_duplicate=True),
    Input("edit-bbs-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_bbs_modal(n_clicks):
    return True


@callback(
    Output("bb-select", "options"),
    Output("menu-bb-select", "options"),
    Input("building-blocks", "data"),
)
def change_bb_options(bb_data):
    if bb_data:
        options = [bb["name"] for bb in bb_data]
        return options, options
    return [], []


@callback(
    Output("selected-bb", "data", allow_duplicate=True),
    Output("bb-select", "value"),
    Output("menu-bb-select", "value"),
    Input("selected-bb", "data"),
    Input("bb-select", "value"),
    Input("menu-bb-select", "value"),
    prevent_initial_call=True,
)
def sync_bb_select(selected, modal_selected, menu_selected):
    if ctx.triggered_id == "bb-select":
        selected = modal_selected
    elif ctx.triggered_id == "menu-bb-select":
        selected = menu_selected
    return selected, selected, selected


@callback(
    Output("bb-bonds-mesh", "state"),
    Output("bb-atoms-mesh", "state"),
    Output("building-block-view", "triggerResetCamera"),
    Input("selected-bb", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
    Input("color-mode-switch", "value"),
    State("building-blocks", "data"),
)
def render_bb(selected_bb, tube_radius, sphere_radius, color_mode_switch, bb_data):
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
     Output("building-block-card", "color"),
     Input("bb-bonds-mesh", "state"),
     Input("bb-atoms-mesh", "state"),
)
def set_bb_card_color(bonds_mesh_state, atoms_mesh_state):
    if bonds_mesh_state == EMPTY_COLORED_MESH_STATE and atoms_mesh_state == EMPTY_COLORED_MESH_STATE:
        return "danger"
    return "primary"


@callback(
    Output("delete-bb-button", "disabled"),
    Output("edit-bb-button", "disabled"),
    Output("edit-fgs-tooltip", "children"),
    Output("new-conformer-tooltip", "children"),
    Input("selected-bb", "data"),
)
def enable_edit_bb_buttons(selected):
    if selected:
        return False, False, "Add atoms to building block to edit functional groups", "Add atoms to building block to generate new conformer"
    return True, True, "Select building block to edit functional groups", "Select building block to generate new conformer"


@callback(
    Output("edit-fgs-button", "disabled"),
    Output("new-conformer-button", "disabled"),
    Input("building-block-card", "color"),
)
def enable_edit_bb_buttons2(card_color):
    if card_color == "primary":
        return False, False
    return True, True


@callback(
    Output("delete-bb-tooltip", "style"),
    Output("edit-bb-tooltip", "style"),
    Output("edit-fgs-tooltip", "style"),
    Output("new-conformer-tooltip", "style"),
    Input("delete-bb-button", "disabled"),
    Input("edit-bb-button", "disabled"),
    Input("edit-fgs-button", "disabled"),
    Input("new-conformer-button", "disabled"),
)
def enable_edit_bb_tooltips(*disabled):
    return [{} if d else {"display": "none"} for d in disabled]


@callback(
    Output("edit-bb-modal", "is_open", allow_duplicate=True),
    Input("edit-bb-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_edit_bb_modal(n_clicks):
    return True


@callback(
    Output("bb-name-input", "value", allow_duplicate=True),
    Input("selected-bb", "data"),
    prevent_initial_call=True,
)
def rename(selected_bb):
    return selected_bb


@callback(
    Output("bb-smiles-input", "value", allow_duplicate=True),
    Output("jsme-editor", "smiles"),
    Output("jsme-editor", "eventSmiles"),
    Input("bb-smiles-input", "value"),
    Input("bb-smiles-input", "readonly"),
    Input("jsme-editor", "eventSmiles"),
    prevent_initial_call=True,
)
def sync_smiles(input, read_only, editor):
    if ctx.triggered_id == "bb-smiles-input" and read_only:
        smiles = input
    elif ctx.triggered_id == "jsme-editor":
        smiles = editor
    else:
        smiles = no_update
    return smiles, smiles, smiles


@callback(
    Output("bb-smiles-input", "value", allow_duplicate=True),
    Input("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def set_smiles(selected_bb, bb_data):
    if selected_bb:
        smiles = smiles_from_dict(get_bb_data(bb_data, selected_bb)["mol"])
        return smiles
    return ""


@callback(
    Output("bb-name-input", "value", allow_duplicate=True),
    Output("bb-smiles-input", "value", allow_duplicate=True),
    Input("reset-edit-bb-button", "n_clicks"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def reset_edit_bb_modal(n_clicks, selected_bb, bb_data):
    if selected_bb:
        smiles = smiles_from_dict(get_bb_data(bb_data, selected_bb)["mol"])
        return selected_bb, smiles
    return selected_bb, ""


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Output("selected-bb", "data", allow_duplicate=True),
    Input("save-edit-bb-button", "n_clicks"),
    State("bb-name-input", "value"),
    State("bb-smiles-input", "value"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def change_bb(n_clicks, name, smiles, selected_bb, bb_data):
    if not name:
        raise PreventUpdate
    names = [bb["name"] for bb in bb_data]
    if name != selected_bb and name in names:
        raise PreventUpdate  # names must be unique
    i = names.index(selected_bb)

    bb_patch = Patch()
    bb_patch[i]["name"] = name
    bb_patch[i]["mol"] = mol_to_dict(smiles_to_mol(smiles)) if smiles else ""
    return bb_patch, name


@callback(
    Output("save-edit-bb-button", "n_clicks"),
    Input("edit-bb-modal", "is_open"),
    State("save-edit-bb-button", "n_clicks"),
)
def save_edit_bb_on_exit(is_open, n_clicks):
    if is_open:
        return no_update
    return n_clicks + 1


@callback(
    Output("bb-name-input", "readonly", allow_duplicate=True),
    Input("bb-name-button", "n_clicks"),
    prevent_initial_call=True,
)
def edit_bb_name(n_clicks):
    return False


@callback(
    Output("bb-name-input", "readonly", allow_duplicate=True),
    Input("bb-name-save-button", "n_clicks"),
    Input("bb-name-input", "n_submit"),
    Input("bb-name-input", "n_blur"),
    State("bb-name-input", "readonly"),
    prevent_initial_call=True,
)
def save_bb_name(button_n_clicks, input_n_submit, input_n_blur, input_readonly):
    if input_readonly:
        # Already saved (e.g., blur from clicking the save button)
        raise PreventUpdate
    return True


@callback(
    Output("bb-name-input", "readonly", allow_duplicate=True),
    Input("bb-name-input-listener", "n_events"),
    State("bb-name-input-listener", "event"),
    prevent_initial_call=True,
)
def bb_name_input_double_click(n_events, event):
    if event:
        return False

@callback(
    Output("bb-name-button", "style"),
    Output("bb-name-save-button", "style"),
    Input("bb-name-input", "readonly"),
)
def bb_name_buttons(readonly):
    if readonly:
        return {}, {"display": "none"}
    return {"display": "none"}, {}


@callback(
    Output("bb-smiles-input", "readonly", allow_duplicate=True),
    Input("bb-smiles-button", "n_clicks"),
    prevent_initial_call=True,
)
def edit_bb_smiles(n_clicks):
    return False


@callback(
    Output("bb-smiles-input", "readonly", allow_duplicate=True),
    Input("bb-smiles-save-button", "n_clicks"),
    Input("bb-smiles-input", "n_submit"),
    Input("bb-smiles-input", "n_blur"),
    State("bb-smiles-input", "readonly"),
    prevent_initial_call=True,
)
def save_bb_smiles(button_n_clicks, input_n_submit, input_n_blur, input_readonly):
    if input_readonly:
        # Already saved (e.g., blur from clicking the save button)
        raise PreventUpdate
    return True


@callback(
    Output("bb-smiles-input", "readonly", allow_duplicate=True),
    Input("bb-smiles-input-listener", "n_events"),
    State("bb-smiles-input-listener", "event"),
    prevent_initial_call=True,
)
def bb_smiles_input_double_click(n_events, event):
    if event:
        return False

@callback(
    Output("bb-smiles-button", "style"),
    Output("bb-smiles-save-button", "style"),
    Input("bb-smiles-input", "readonly"),
)
def bb_smiles_buttons(readonly):
    if readonly:
        return {}, {"display": "none"}
    return {"display": "none"}, {}


@callback(
   Output("building-blocks", "data", allow_duplicate=True),
   Output("selected-bb", "data", allow_duplicate=True),
   Output("edit-bb-modal", "is_open", allow_duplicate=True),
   Input("add-bb-button", "n_clicks"),
   State("building-blocks", "data"),
   prevent_initial_call=True,
)
def add_new_bb(n_clicks, bb_data):
    name = unique_bb_name(bb_data)
    new_bb = {
        "name": name,
        "mol":  "",
        "vertices": None
    }
    bb_patch = Patch()
    bb_patch.append(new_bb)
    return bb_patch, name, True


@callback(
    Output("building-blocks-modal", "is_open", allow_duplicate=True),
    Output("add-bb-button", "n_clicks"),
    Input("menu-add-bb-button", "n_clicks"),
    State("add-bb-button", "n_clicks"),
    prevent_initial_call=True,
)
def menu_add_new_bb(menu_n_clicks, n_clicks):
    return True, n_clicks + 1


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Output("selected-bb", "data", allow_duplicate=True),
    Input("delete-bb-button", "n_clicks"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def delete_bb(n_clicks, selected_bb, bb_data):
    names = [bb["name"] for bb in bb_data]
    i = names.index(selected_bb)
    bb_patch = Patch()
    del bb_patch[i]
    return bb_patch, None


@callback(
     Output("bb-menu-card", "color"),
     Input("building-blocks", "data"),
)
def set_mol_card_color(bb_data):
    if bb_data:
        return "primary"
    return "danger"


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Output("selected-bb", "data", allow_duplicate=True),
    Input("reset-building-blocks-button", "n_clicks"),
    State("mol-building-blocks", "data"),
    State("selected-bb", "data"),
    prevent_initial_call=True,
)
def reset_bbs_modal(n_clicks, mol_bb_data, selected_bb):
    names = [bb["name"] for bb in mol_bb_data] if mol_bb_data else []
    if selected_bb not in names:
        selected_bb = None  # selected building block no longer exists
    return mol_bb_data, selected_bb


@callback(
    Output("mol-building-blocks", "data"),
    Input("save-building-blocks-button", "n_clicks"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def save_bbs(n_clicks, bb_data):
    return bb_data


@callback(
    Output("save-building-blocks-button", "n_clicks"),
    Input("building-blocks-modal", "is_open"),
    State("save-building-blocks-button", "n_clicks"),
)
def save_bbs_on_exit(is_open, n_clicks):
    if is_open:
        return no_update
    return n_clicks + 1


@callback(
    Output("bb-image", "src"),
    Output("bb-menu-card", "class_name"),
    Input("selected-bb", "data"),
    Input("building-blocks", "data"),
    Input("color-mode-switch", "value"),
)
def draw_bb(selected_bb, bb_data, color_mode_switch):
    if selected_bb:
        bb_mol_data = get_bb_data(bb_data, selected_bb)["mol"]
        if bb_mol_data:
            bb_rdkit = rdkit_mol_from_dict(bb_mol_data)
            AllChem.Compute2DCoords(bb_rdkit, clearConfs=True)
            drawer = Draw.MolDraw2DCairo(500, 300)
            opts = drawer.drawOptions()
            if not color_mode_switch:
                Draw.SetDarkMode(opts)
            # After SetDarkMode, which replaces the palette
            opts.setAtomPalette(get_rdkit_atom_palette(color_mode_switch))
            opts.clearBackground = False  # transparent background
            drawer.DrawMolecule(bb_rdkit)
            drawer.FinishDrawing()
            src = "data:image/png;base64," + base64.b64encode(drawer.GetDrawingText()).decode()
            return src, "horizontal-card"
    return "", "horizontal-card no-image"
