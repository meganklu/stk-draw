"""
Single Atom Functional Group Callbacks
======================================


Callbacks for the modal that adds single atom functional groups.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    no_update,
)
import stk
from stk_utils.stk_dict import mol_from_dict, mol_to_dict, rdkit_mol_from_dict
from utils.rdkit_drawing import draw_png

from callbacks.building_blocks.functional_groups import save_new_fgs


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Input("add-single-atom-fg-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_add_single_atom_fg_modal(n_clicks):
    return "add-single-atom-fg-modal"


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
    Input("color-mode-toggle", "computedColorScheme"),
    Input("single-atom-fg-select", "value"),
)
def draw_single_atom_fg(selected_bb, bb_data, color_mode, selected_atom):
    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            return draw_png(
                rdkit_mol_from_dict(bb_mol_data),
                1000,
                600,
                color_mode,
                add_atom_indices=True,
                highlight_atoms=[int(selected_atom)] if selected_atom else None,
            )
    return ""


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
    Output("bb-modal-stack", "close", allow_duplicate=True),
    Output("building-blocks", "data", allow_duplicate=True),
    Output("fg-select", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Output("single-atom-fg-select", "value", allow_duplicate=True),
    Output("single-atom-fg-quantity-input", "value"),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("add-single-atom-fg-save-button", "n_clicks"),
    State("building-blocks", "data"),
    State("selected-bb", "data"),
    State("single-atom-fg-select", "value"),
    State("single-atom-fg-quantity-input", "value"),
    prevent_initial_call=True,
)
def add_single_atom_fg(n_clicks, bb_data, selected_bb, atom_id, quantity):
    bb_mol_data = bb_data[int(selected_bb)]["mol"]
    bb_mol = mol_from_dict(bb_mol_data)

    atom = next(bb_mol.get_atoms(int(atom_id)))
    new_mol = stk.BuildingBlock.init_from_molecule(
        molecule=bb_mol,
        functional_groups=(
            stk.SingleAtom(atom) for i in range(quantity)
        )
    )
    new_fgs = mol_to_dict(new_mol)["functional_groups"] or []
    description = f"single atom (atom {atom_id}: {atom.__class__.__name__})"
    bb_patch, options, selected_fg, notification = save_new_fgs(bb_data, selected_bb, new_fgs, description)
    return "add-single-atom-fg-modal", bb_patch, options, selected_fg, None, 1, notification
