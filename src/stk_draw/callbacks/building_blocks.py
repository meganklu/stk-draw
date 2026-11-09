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
from rdkit import Chem
from rdkit.Chem import AllChem, Draw
import atomlite

from settings.atom_colors import get_rdkit_atom_palette

from stk_utils.stk_dict import (
    mol_to_dict,
    mol_from_dict,
    smiles_to_mol,
    smiles_from_dict,
    canonical_smiles,
    rdkit_mol_from_dict,
)
from stk_utils.building_blocks import unique_bb_name
from mesh_states.stk_molecule import (
    atoms_mesh_state,
    bonds_mesh_state,
)
from mesh_states.empty import EMPTY_COLORED_MESH_STATE

@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Input("edit-bbs-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_bbs_modal(n_clicks):
    return "building-blocks-modal"


@callback(
    Output("bb-select", "data"),
    Output("menu-bb-select", "data"),
    Input("building-blocks", "data"),
)
def change_bb_options(bb_data):
    if bb_data:
        options = [{"label": bb["name"], "value": str(i)} for i, bb in enumerate(bb_data)]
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
    Output("rendered-bb-atomlite", "data"),
    Output("building-block-loading-overlay", "visible"),
    Input("selected-bb", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
    Input("color-mode-switch", "checked"),
    Input("building-block-view-settled", "data"),
    Input("building-blocks", "data"),
    State("rendered-bb-atomlite", "data"),
)
def render_bb(selected_bb, tube_radius, sphere_radius, color_mode_switch, vtk_settled, bb_data, rendered_atomlite):
    bb_mol_data = bb_data[int(selected_bb)]["mol"] if selected_bb else ""
    atomlite = bb_mol_data["atomlite"] if bb_mol_data else None
    # Renames and functional group saves don't change what is drawn
    if ctx.triggered_id == "building-blocks" and atomlite == rendered_atomlite:
        raise PreventUpdate
    # Keep the camera when only the atom colors change
    reset = no_update if ctx.triggered_id == "color-mode-switch" else time.time()
    if bb_mol_data:
        bb = mol_from_dict(bb_mol_data)
        return (
            bonds_mesh_state(bb, sphere_radius * 3, tube_radius * 3, color_mode_switch),
            atoms_mesh_state(bb, sphere_radius * 3, color_mode_switch),
            reset,
            atomlite,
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
    Output("delete-bb-button", "disabled"),
    Output("edit-bb-button", "disabled"),
    Output("edit-fgs-tooltip", "label"),
    Output("new-conformer-tooltip", "label"),
    Input("selected-bb", "data"),
)
def enable_edit_bb_buttons(selected):
    if selected:
        return False, False, "Add atoms to building block to edit functional groups", "Add atoms to building block to generate new conformer"
    return True, True, "Select building block to edit functional groups", "Select building block to generate new conformer"


@callback(
    Output("edit-fgs-button", "disabled"),
    Output("new-conformer-button", "disabled"),
    Input("building-block-card", "data-status"),
)
def enable_edit_bb_buttons2(card_color):
    if card_color == "primary":
        return False, False
    return True, True


@callback(
    Output("delete-bb-tooltip", "disabled"),
    Output("edit-bb-tooltip", "disabled"),
    Output("edit-fgs-tooltip", "disabled"),
    Output("new-conformer-tooltip", "disabled"),
    Input("delete-bb-button", "disabled"),
    Input("edit-bb-button", "disabled"),
    Input("edit-fgs-button", "disabled"),
    Input("new-conformer-button", "disabled"),
)
def enable_edit_bb_tooltips(*disabled):
    return [not d for d in disabled]


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Input("edit-bb-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_edit_bb_modal(n_clicks):
    return "edit-bb-modal"


@callback(
    Output("bb-name-input", "value", allow_duplicate=True),
    Input("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def rename(selected_bb, bb_data):
    if selected_bb:
        return bb_data[int(selected_bb)]["name"]
    return ""


@callback(
    Output("bb-smiles-input", "value", allow_duplicate=True),
    Output("jsme-editor", "smiles"),
    Output("jsme-editor", "eventSmiles"),
    Input("bb-smiles-input", "value"),
    Input("jsme-editor", "eventSmiles"),
    prevent_initial_call=True,
)
def sync_smiles(input, editor):
    smiles = editor if ctx.triggered_id == "jsme-editor" else input
    return smiles, smiles, smiles


@callback(
    Output("bb-smiles-input", "value", allow_duplicate=True),
    Input("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def set_smiles(selected_bb, bb_data):
    if selected_bb:
        smiles = smiles_from_dict(bb_data[int(selected_bb)]["mol"])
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
        bb = bb_data[int(selected_bb)]
        return bb["name"], smiles_from_dict(bb["mol"])
    return "", ""


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Input("save-edit-bb-button", "n_clicks"),
    State("bb-name-input", "value"),
    State("bb-smiles-input", "value"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def change_bb(n_clicks, name, smiles, selected_bb, bb_data):
    if not name or not selected_bb:
        raise PreventUpdate
    i = int(selected_bb)
    names = [bb["name"] for bb in bb_data]
    name_changed = name != names[i]
    if name_changed and name in names:
        raise PreventUpdate  # names must be unique TODO: add warning about this
    # Only update if change is made to the name/building block
    mol_changed = canonical_smiles(smiles) != canonical_smiles(smiles_from_dict(bb_data[i]["mol"]))
    if not name_changed and not mol_changed:
        raise PreventUpdate
    bb_patch = Patch()
    if name_changed:
        bb_patch[i]["name"] = name
    if mol_changed:
        bb_patch[i]["mol"] = mol_to_dict(smiles_to_mol(smiles)) if smiles else ""
    return bb_patch


@callback(
   Output("building-blocks", "data", allow_duplicate=True),
   Output("selected-bb", "data", allow_duplicate=True),
   Output("bb-modal-stack", "open", allow_duplicate=True),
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
    return bb_patch, str(len(bb_data)), "edit-bb-modal"


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Output("add-bb-button", "n_clicks"),
    Input("menu-add-bb-button", "n_clicks"),
    State("add-bb-button", "n_clicks"),
    prevent_initial_call=True,
)
def menu_add_new_bb(menu_n_clicks, n_clicks):
    return "building-blocks-modal", n_clicks + 1


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Output("selected-bb", "data", allow_duplicate=True),
    Input("delete-bb-button", "n_clicks"),
    State("selected-bb", "data"),
    prevent_initial_call=True,
)
def delete_bb(n_clicks, selected_bb):
    bb_patch = Patch()
    del bb_patch[int(selected_bb)]
    return bb_patch, None


@callback(
     Output("bb-menu-card", "data-status"),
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
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def reset_bbs_modal(n_clicks, mol_bb_data, selected_bb, bb_data):
    # Indices can shift between versions, so find the selection again by name
    selected_name = bb_data[int(selected_bb)]["name"] if selected_bb else None
    names = [bb["name"] for bb in mol_bb_data] if mol_bb_data else []
    if selected_name not in names:
        return mol_bb_data, None  # selected building block no longer exists
    return mol_bb_data, str(names.index(selected_name))


@callback(
    Output("mol-building-blocks", "data"),
    Input("save-building-blocks-button", "n_clicks"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def save_bbs(n_clicks, bb_data):
    return bb_data


@callback(
    Output("bb-image", "src"),
    Output("bb-menu-card", "className"),
    Input("selected-bb", "data"),
    Input("building-blocks", "data"),
    Input("color-mode-switch", "checked"),
)
def draw_bb(selected_bb, bb_data, color_mode_switch):
    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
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


@callback(
    Output("save-building-blocks-button", "n_clicks"),
    Output("save-edit-bb-button", "n_clicks"),
    Output("save-edit-fg-button", "n_clicks"),
    Output("bb-modal-stack-previous-state", "data"),
    Input("bb-modal-stack", "state"),
    State("save-building-blocks-button", "n_clicks"),
    State("save-edit-bb-button", "n_clicks"),
    State("save-edit-fg-button", "n_clicks"),
    State("bb-modal-stack-previous-state", "data"),
)
def save_modals_on_exit(state, bbs_n_clicks, edit_bb_n_clicks, edit_fg_n_clicks, previous):
    state = state or {}

    def save_on_exit(modal, n_clicks):
        # On page load (no previous state) save every modal to build the molecule
        was_open = previous is None or previous.get(modal, False)
        return n_clicks + 1 if was_open and not state.get(modal, False) else no_update

    return (
        save_on_exit("building-blocks-modal", bbs_n_clicks),
        save_on_exit("edit-bb-modal", edit_bb_n_clicks),
        save_on_exit("edit-fg-modal", edit_fg_n_clicks),
        state,
    )


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Input("new-conformer-button", "n_clicks"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def new_conformer(n_clicks, selected_bb, bb_data):
    if not selected_bb:
        raise PreventUpdate
    i = int(selected_bb)
    rdkit_mol = rdkit_mol_from_dict(bb_data[i]["mol"])
    Chem.SanitizeMol(rdkit_mol)

    # TODO: change this from stk code
    params = AllChem.ETKDGv2()
    random_seed = n_clicks
    params.randomSeed = random_seed
    if AllChem.EmbedMolecule(rdkit_mol, params) == -1:
        raise RuntimeError(
            f"Embedding with seed value of {random_seed} failed."
        )
    AllChem.Kekulize(rdkit_mol)

    bb_patch = Patch()
    bb_patch[i]["mol"]["atomlite"] = atomlite.json_from_rdkit(rdkit_mol)
    return bb_patch


@callback(
    Output("new-conformer-button", "n_clicks"),
    Input("selected-bb", "data"),
)
def reset_new_conformer_button(selected_bb):
    # First click of the button does not change the conformer if n_clicks reset to 0
    return 1
