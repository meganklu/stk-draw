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
from utils.rdkit_drawing import draw_image

from callbacks.building_blocks.functional_groups import save_new_fgs


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Input("fg-single-atom-modal-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_add_single_atom_fg_modal(n_clicks):
    return "fg-single-atom-modal"


@callback(
    Output("fg-single-atom-select", "data"),
    Output("fg-single-atom-select", "value"),
    Input("bbs", "data"),
    Input("bb-selected", "data"),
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
    Output("fg-single-atom-image", "src"),
    Input("bb-selected", "data"),
    Input("bbs", "data"),
    Input("color-mode-toggle", "computedColorScheme"),
    Input("fg-single-atom-select", "value"),
)
def draw_single_atom_fg(selected_bb, bb_data, color_mode, selected_atom):
    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            return draw_image(
                rdkit_mol_from_dict(bb_mol_data),
                1000,
                600,
                color_mode,
                add_atom_indices=True,
                highlights={"atom": [int(selected_atom)]} if selected_atom else None,
            )
    return ""


@callback(
     Output("fg-single-atom-image-card", "data-status"),
     Input("fg-single-atom-image", "src"),
)
def set_single_atom_fg_card_color(src):
    if src:
        return "primary"
    return "danger"


@callback(
    Output("fg-single-atom-add-button", "disabled"),
    Output("fg-single-atom-add-tooltip", "label"),
    Input("fg-single-atom-select", "value"),
    Input("fg-single-atom-quantity-input", "value"),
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
    Output("bbs", "data", allow_duplicate=True),
    Output("fg-select", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Output("fg-single-atom-select", "value", allow_duplicate=True),
    Output("fg-single-atom-quantity-input", "value"),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("fg-single-atom-add-button", "n_clicks"),
    State("bbs", "data"),
    State("bb-selected", "data"),
    State("fg-single-atom-select", "value"),
    State("fg-single-atom-quantity-input", "value"),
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
    return "fg-single-atom-modal", bb_patch, options, selected_fg, None, 1, notification
