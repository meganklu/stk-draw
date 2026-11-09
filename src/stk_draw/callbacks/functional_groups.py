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
import base64
import time
import stk
from rdkit import Chem
from rdkit.Chem import AllChem, Draw

from settings.atom_colors import get_rdkit_atom_palette
from stk_utils.stk_dict import mol_from_dict, mol_to_dict, rdkit_mol_from_dict
from stk_utils.functional_group_factories import get_fg_factory_string, get_fg_factory_defaults, get_atom_indices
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
    Input("color-mode-switch", "checked"),
    Input("functional-group-view-settled", "data"),
)
def render_fg_bb(selected_bb, tube_radius, sphere_radius, bb_data, color_mode_switch, vtk_settled):
    # Keep the camera when only the atom colors change
    reset = no_update if ctx.triggered_id == "color-mode-switch" else time.time()
    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            bb = mol_from_dict(bb_mol_data)
            return (
                bonds_mesh_state(bb, sphere_radius * 3, tube_radius * 3, color_mode_switch),
                atoms_mesh_state(bb, sphere_radius * 3, color_mode_switch),
                reset,
            )
    return EMPTY_COLORED_MESH_STATE, EMPTY_COLORED_MESH_STATE, reset


@callback(
     Output("functional-group-card", "data-status"),
     Input("fg-bonds-mesh", "state"),
     Input("fg-atoms-mesh", "state"),
)
def set_fg_bb_card_color(bonds_mesh_state, atoms_mesh_state):
    if bonds_mesh_state == EMPTY_COLORED_MESH_STATE and atoms_mesh_state == EMPTY_COLORED_MESH_STATE:
        return "danger"
    return "primary"


@callback(
    Output("fg-highlight-atom-mesh", "state"),
    Output("fg-highlight-atom-rep", "actor"),
    Input("selected-bb-atoms", "data"),
    Input("sphere-radius", "data"),
    Input("selected-bb", "data"),
    Input("building-blocks", "data"),
)
def render_fg_bb_selected_atoms(selected_atoms, sphere_radius, selected_bb, bb_data):
    if "selected-bb.data" in ctx.triggered_prop_ids:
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


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Input("edit-fgs-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_edit_fg_modal(n_clicks):
    return "edit-fg-modal"


@callback(
    Output("selected-bb-fgs", "data", allow_duplicate=True),
    Input("building-blocks", "data"),
    Input("selected-bb", "data"),
    prevent_initial_call=True,
)
def set_selected_bb_fgs(bb_data, selected_bb):
    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            return bb_mol_data["functional_groups"]
    return []

@callback(
    Output("fg-select", "data"),
    Input("selected-bb-fgs", "data"),
)
def change_fg_options(fgs):
    return fg_options(fgs)


def fg_options(fgs):
    if fgs:
        return [{"label": str(fg), "value": str(i)} for i, fg in enumerate(fgs)]
    return []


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
    Output("selected-bb-fgs", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Input("delete-fg-button", "n_clicks"),
    State("fg-select", "value"),
    prevent_initial_call=True,
)
def delete_fg(n_clicks, selected):
    fg_patch = Patch()
    del fg_patch[int(selected)]
    return fg_patch, None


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
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            return bb_mol_data["functional_groups"], None
    return [], None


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
    i = int(selected_bb)
    if not bb_data[i]["mol"]:
        raise PreventUpdate  # no molecule to store functional groups on

    bb_patch = Patch()
    bb_patch[i]["mol"]["functional_groups"] = fgs or []
    return bb_patch


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("selected-bb", "data"),
    Input("fg-select", "value"),
    prevent_initial_call=True,
)
def reset_selected_atoms(selected_bb, selected_fg):
    return None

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
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Input("add-fg-factory-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_add_fg_factory_modal(n_clicks):
    return "add-fg-factory-modal"


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Output("fg-factory-select", "value", allow_duplicate=True),
    Input("add-smarts-fg-factory-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_add_smarts_fg_factory_modal(n_clicks):
    return "add-fg-factory-modal", "SMARTS functional group factory"


@callback(
    Output("fg-string-input", "readOnly"),
    Output("fg-string-input", "required"),
    Input("fg-factory-select", "value"),
)
def enable_fg_string_edit(fg_factory):
    if fg_factory == "SMARTS functional group factory":
        return False, True
    return True, False


@callback(
    Output("fg-string-row", "style"),
    Output("bonders-select", "style"),
    Output("deleters-select", "style"),
    Output("placers-select", "style"),
    Input("fg-factory-select", "value"),
)
def show_factory_options(fg_factory):
    if fg_factory == "Ring amine factory":
        return (
            {},
            {"display": "none"},
            {"display": "none"},
            {"display": "none"},
        )
    elif fg_factory:
        return {}, {}, {}, {}
    return (
        {"display": "none"},
        {"display": "none"},
        {"display": "none"},
        {"display": "none"},
    )


@callback(
    Output("fg-string-input", "value"),
    Input("fg-factory-select", "value"),
)
def set_factory_string(fg_factory):
    return get_fg_factory_string(fg_factory)


@callback(
    Output("bonders-select", "value"),
    Output("deleters-select", "value"),
    Output("placers-select", "value"),
    Input("bonders-select", "data"),
    Input("deleters-select", "data"),
    Input("placers-select", "data"),
    Input("fg-factory-select", "value"),
)
def set_factory_defaults(bonders_options, deleters_options, placers_options, fg_factory):
    # dmc.MultiSelect values are lists of strings
    return [[str(i) for i in atoms or []] for atoms in get_fg_factory_defaults(fg_factory)]


@callback(
    Output("bonders-select", "data"),
    Output("deleters-select", "data"),
    Output("placers-select", "data"),
    Input("fg-string-input", "value"),
)
def set_factory_atom_options(fg_string):
    # dmc.MultiSelect values are strings
    options = [str(i) for i in get_atom_indices(fg_string)]
    return options, options, options


@callback(
    Output("add-fg-factory-save-button", "disabled"),
    Output("add-fg-factory-save-tooltip", "label"),
    Input("fg-factory-select", "value"),
    Input("fg-string-input", "value"),
    Input("bonders-select", "value"),
)
def enable_add_fg_button(fg_factory, fg_string, bonders):
    if fg_factory == "Ring amine factory":
        return False, no_update
    if fg_string and bonders:
        return False, no_update
    if fg_string:
        return True, "Select bonders to add functional group factory"
    return True, "Input SMARTS string and select bonders to add functional group factory"


@callback(
    Output("bb-modal-stack", "close", allow_duplicate=True),
    Output("selected-bb-fgs", "data", allow_duplicate=True),
    Output("fg-select", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Output("fg-factory-select", "value", allow_duplicate=True),
    Input("add-fg-factory-save-button", "n_clicks"),
    State("building-blocks", "data"),
    State("selected-bb", "data"),
    State("selected-bb-fgs", "data"),
    State("fg-factory-select", "value"),
    State("fg-string-input", "value"),
    State("bonders-select", "value"),
    State("deleters-select", "value"),
    State("placers-select", "value"),
    prevent_initial_call=True,
)
def add_fg_factory(n_clicks, bb_data, selected_bb, fgs, fg_factory, fg_string, bonders, deleters, placers):
    bb_mol_data = bb_data[int(selected_bb)]["mol"]
    bb_mol = mol_from_dict(bb_mol_data)

    if fg_factory == "Ring amine factory":
        new_mol = stk.BuildingBlock.init_from_molecule(
            molecule=bb_mol,
            functional_groups=stk.RingAmineFactory()
        )
    else:
        new_mol = stk.BuildingBlock.init_from_molecule(
            molecule=bb_mol,
            functional_groups=stk.SmartsFunctionalGroupFactory(
                fg_string,
                [int(i) for i in bonders],
                [int(i) for i in deleters],
                # None means placers default to the bonders (TODO: make note/tooltip/info about this)
                [int(i) for i in placers] or None,
            ),
        )
    fgs = fgs or []
    new_fgs = mol_to_dict(new_mol)["functional_groups"]
    all_fgs = fgs + new_fgs
    # Select the first of the new fgs (or clear the selection)
    selected_fg = str(len(fgs)) if new_fgs else None
    return "add-fg-factory-modal", all_fgs, fg_options(all_fgs), selected_fg, None


@callback(
     Output("fg-factory-image-card", "data-status"),
     Input("fg-factory-image", "src"),
)
def set_fg_factory_card_color(src):
    if src:
        return "primary"
    return "danger"


@callback(
    Output("fg-factory-image", "src"),
    Input("fg-string-input", "value"),
    Input("color-mode-switch", "checked"),
)
def draw_smarts(fg_string, color_mode_switch):
    if fg_string:
        fg_rdkit = Chem.MolFromSmarts(fg_string)
        if fg_rdkit:
            AllChem.Compute2DCoords(fg_rdkit, clearConfs=True)
            drawer = Draw.MolDraw2DCairo(300, 300)
            opts = drawer.drawOptions()
            if not color_mode_switch:
                Draw.SetDarkMode(opts)
            # After SetDarkMode, which replaces the palette
            opts.setAtomPalette(get_rdkit_atom_palette(color_mode_switch))
            opts.clearBackground = False  # transparent background
            drawer.DrawMolecule(fg_rdkit)
            drawer.FinishDrawing()
            src = "data:image/png;base64," + base64.b64encode(drawer.GetDrawingText()).decode()
            return src
    return ""


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Input("add-single-atom-fg-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_add_single_atom_fg_modal(n_clicks):
    return "add-single-atom-fg-modal"


@callback(
     Output("single-atom-fg-image-card", "data-status"),
     Input("single-atom-fg-image", "src"),
)
def set_single_atom_fg_card_color(src):
    if src:
        return "primary"
    return "danger"


@callback(
    Output("add-single-atom-fg-save-button", "disabled"),
    Output("add-single-atom-fg-save-tooltip", "label"),
    Input("single-atom-fg-select", "value"),
    Input("single-atom-fg-quantity-input", "value"),
)
def enable_add_single_atom_fg_button(atom, quantity):
    if atom and quantity:
        return False, no_update
    if atom:
        return True, "Enter quantity to add single atom functional group(s)"
    if quantity:
        return True, "Select atom to add single atom functional group(s)"
    return True, "Select atom and enter quantity to add single atom functional group(s)"


@callback(
    Output("single-atom-fg-select", "data"),
    Output("single-atom-fg-select", "value"),
    Input("building-blocks", "data"),
    Input("selected-bb", "data"),
)
def set_single_atom_fg_select(bb_data, selected_bb):
    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            bb_mol = mol_from_dict(bb_mol_data)
            atoms = bb_mol.get_atoms()
            return (
                [
                    {"value": str(atom.get_id()), "label": f"Atom {atom.get_id()}: {atom.__class__.__name__} with charge {atom.get_charge()}"}
                    for atom in atoms
                ],
                None,
            )
    return [], no_update


@callback(
    Output("single-atom-fg-image", "src"),
    Input("selected-bb", "data"),
    Input("building-blocks", "data"),
    Input("color-mode-switch", "checked"),
    Input("single-atom-fg-select", "value"),
)
def draw_single_atom_fg(selected_bb, bb_data, color_mode_switch, selected_atom):
    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            bb_rdkit = rdkit_mol_from_dict(bb_mol_data)
            AllChem.Compute2DCoords(bb_rdkit, clearConfs=True)
            drawer = Draw.MolDraw2DCairo(1000, 600)
            opts = drawer.drawOptions()
            if not color_mode_switch:
                Draw.SetDarkMode(opts)
            # After SetDarkMode, which replaces the palette
            opts.setAtomPalette(get_rdkit_atom_palette(color_mode_switch))
            opts.clearBackground = False  # transparent background
            opts.addAtomIndices = True # label with atom ids
            if selected_atom:
                drawer.DrawMolecule(
                    bb_rdkit,
                    highlightAtoms=[int(selected_atom)], # TODO: change highlight atom color/style
                )
            else:
                drawer.DrawMolecule(bb_rdkit)
            drawer.FinishDrawing()
            src = "data:image/png;base64," + base64.b64encode(drawer.GetDrawingText()).decode()
            return src
    return ""


@callback(
    Output("bb-modal-stack", "close", allow_duplicate=True),
    Output("selected-bb-fgs", "data", allow_duplicate=True),
    Output("fg-select", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Output("single-atom-fg-select", "value", allow_duplicate=True),
    Output("single-atom-fg-quantity-input", "value"),
    Input("add-single-atom-fg-save-button", "n_clicks"),
    State("building-blocks", "data"),
    State("selected-bb", "data"),
    State("selected-bb-fgs", "data"),
    State("single-atom-fg-select", "value"),
    State("single-atom-fg-quantity-input", "value"),
    prevent_initial_call=True,
)
def add_single_atom_fg(n_clicks, bb_data, selected_bb, fgs, atom_id, quantity):
    bb_mol_data = bb_data[int(selected_bb)]["mol"]
    bb_mol = mol_from_dict(bb_mol_data)

    atom = next(bb_mol.get_atoms(int(atom_id)))
    new_mol = stk.BuildingBlock.init_from_molecule(
        molecule=bb_mol,
        functional_groups=(
            stk.SingleAtom(atom) for i in range(quantity)
        )
    )
    fgs = fgs or []
    new_fgs = mol_to_dict(new_mol)["functional_groups"]
    all_fgs = fgs + new_fgs
    # Select the first of the new fgs (or clear the selection)
    selected_fg = str(len(fgs)) if new_fgs else None
    return "add-single-atom-fg-modal", all_fgs, fg_options(all_fgs), selected_fg, None, 1
