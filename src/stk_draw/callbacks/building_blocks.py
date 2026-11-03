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
import ast
import base64
import io
from rdkit.Chem import AllChem, Draw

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
from mesh_states.selection import highlight_spheres_mesh_state
from mesh_states.empty import EMPTY_MESH_STATE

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
    State("building-block-view", "triggerResetCamera"),
)
def render_bb(selected_bb, tube_radius, sphere_radius, color_mode_switch, bb_data, n_resets):
    # Keep the camera when only the atom colors change
    reset = no_update if ctx.triggered_id == "color-mode-switch" else n_resets + 1
    if selected_bb:
        bb_mol_data = get_bb_data(bb_data, selected_bb)["mol"]
        if bb_mol_data:
            bb = mol_from_dict(bb_mol_data)
            return (
                bonds_mesh_state(bb, sphere_radius * 3, tube_radius * 3, color_mode_switch),
                atoms_mesh_state(bb, sphere_radius * 3, color_mode_switch),
                reset,
            )
    return EMPTY_MESH_STATE, EMPTY_MESH_STATE, reset


@callback(
     Output("building-block-card", "color"),
     Input("bb-bonds-mesh", "state"),
     Input("bb-atoms-mesh", "state"),
)
def set_bb_card_color(bonds_mesh_state, atoms_mesh_state):
    if bonds_mesh_state == EMPTY_MESH_STATE and atoms_mesh_state == EMPTY_MESH_STATE:
        return "danger"
    return "primary"


@callback(
    Output("delete-bb-button", "disabled"),
    Output("edit-bb-button", "disabled"),
    Output("edit-fgs-button", "disabled"),
    Output("new-conformer-button", "disabled"),
    Input("selected-bb", "data"),
)
def enable_edit_bb_buttons(selected):
    if selected:
        return False, False, False, False
    return True, True, True, True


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
    Input("jsme-editor", "eventSmiles"),
    prevent_initial_call=True,
)
def sync_smiles(input, editor):
    smiles = input if ctx.triggered_id == "bb-smiles-input" else editor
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
        # Already saved, e.g. blur from clicking the save button
        raise PreventUpdate
    return True


@callback(
    Output("bb-name-input", "readonly", allow_duplicate=True),
    Input("bb-name-input-listener", "event"),
    prevent_initial_call=True,
)
def bb_name_input_double_click(event):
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
        # Already saved, e.g. blur from clicking the save button
        raise PreventUpdate
    return True


@callback(
    Output("bb-smiles-input", "readonly", allow_duplicate=True),
    Input("bb-smiles-input-listener", "event"),
    prevent_initial_call=True,
)
def bb_smiles_input_double_click(event):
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
    return bb_patch, ""


@callback(
    Output("fg-bb-bonds-mesh", "state"),
    Output("fg-bb-atoms-mesh", "state"),
    Output("fg-building-block-view", "triggerResetCamera"),
    Input("selected-bb", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
    Input("building-blocks", "data"),
    Input("color-mode-switch", "value"),
    State("fg-building-block-view", "triggerResetCamera"),
)
def render_fg_bb(selected_bb, tube_radius, sphere_radius, bb_data, color_mode_switch, n_resets):
    # Keep the camera when only the atom colors change
    reset = no_update if ctx.triggered_id == "color-mode-switch" else n_resets + 1
    if selected_bb:
        bb_mol_data = get_bb_data(bb_data, selected_bb)["mol"]
        if bb_mol_data:
            bb = mol_from_dict(bb_mol_data)
            return (
                bonds_mesh_state(bb, sphere_radius * 3, tube_radius * 3, color_mode_switch),
                atoms_mesh_state(bb, sphere_radius * 3, color_mode_switch),
                reset,
            )
    return EMPTY_MESH_STATE, EMPTY_MESH_STATE, reset


@callback(
    Output("fg-highlight-bb-atom-mesh", "state"),
    Output("fg-highlight-bb-atom-rep", "actor"),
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
        selected_bb = ""  # selected building block no longer exists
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
        return [str(fg) for fg in fgs]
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
    fg_patch.remove(ast.literal_eval(selected)) # TODO: check if this is removing only the first instance that matches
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
    prevent_initial_call=True,
)
def select_fg_atoms(n_clicks, selected):
    return ast.literal_eval(selected)["atoms"]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("select-fg-bonders-button", "n_clicks"),
    State("fg-select", "value"),
    prevent_initial_call=True,
)
def select_fg_bonders(n_clicks, selected):
    return ast.literal_eval(selected)["bonders"]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("select-fg-deleters-button", "n_clicks"),
    State("fg-select", "value"),
    prevent_initial_call=True,
)
def select_fg_deleters(n_clicks, selected):
    return ast.literal_eval(selected)["deleters"]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("select-fg-placers-button", "n_clicks"),
    State("fg-select", "value"),
    prevent_initial_call=True,
)
def select_fg_placers(n_clicks, selected):
    return ast.literal_eval(selected)["placers"]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("fg-select", "value"),
    prevent_initial_call=True,
)
def deselect_fg_atoms(selected):
    return None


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
            opts.clearBackground = False  # transparent background
            drawer.DrawMolecule(bb_rdkit)
            drawer.FinishDrawing()
            src = "data:image/png;base64," + base64.b64encode(drawer.GetDrawingText()).decode()
            return src, "horizontal-card"
    return "", "horizontal-card no-image"
