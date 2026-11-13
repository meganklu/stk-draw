"""
Functional Groups Callbacks
===========================


Callbacks for editing and rendering the functional groups of building blocks.

Sections:
    - Edit functional groups tab
    - Atom selection
    - Functional group factory modal
    - Single atom functional group modal
    - Rendering
"""


from dash import (
    callback,
    ctx,
    Input,
    Output,
    State,
    no_update,
    Patch,
    ALL,
)
from dash.exceptions import PreventUpdate
import stk
from rdkit import Chem

from stk_utils.stk_dict import mol_from_dict, mol_to_dict, rdkit_mol_from_dict
from stk_utils.functional_group_factories import get_fg_factory_string, get_fg_factory_defaults, get_atom_indices
from mesh_states.selection import highlight_spheres_mesh_state
from utils.rdkit_drawing import draw_png
from components.common.notification import notify


def fg_options(fgs):
    """Options for the functional group select, labelled by functional group."""
    if fgs:
        return [{"label": str(fg), "value": str(i)} for i, fg in enumerate(fgs)]
    return []


def selected_bb_fgs(bb_data, selected_bb):
    """The functional groups of the selected building block."""
    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            return bb_mol_data["functional_groups"] or []
    return []


# Edit functional groups tab
@callback(
    Output("fg-select", "data"),
    Input("building-blocks", "data"),
    Input("selected-bb", "data"),
)
def change_fg_options(bb_data, selected_bb):
    return fg_options(selected_bb_fgs(bb_data, selected_bb))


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
    Output("building-blocks", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("delete-fg-button", "n_clicks"),
    State("fg-select", "value"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def delete_fg(n_clicks, selected, selected_bb, bb_data):
    if not selected or not selected_bb:
        raise PreventUpdate
    i = int(selected_bb)
    bb_patch = Patch()
    del bb_patch[i]["mol"]["functional_groups"][int(selected)]
    return bb_patch, None, notify(
        f"Deleted functional group {selected} from building block {bb_data[i]['name']}",
        "success",
    )


def save_new_fgs(bb_data, selected_bb, new_fgs, description):
    """
    Return `(bb_patch, fg_options, selected_fg, notification)` for adding
    `new_fgs` to the selected building block.
    """
    i = int(selected_bb)
    name = bb_data[i]["name"]
    if not new_fgs:
        return no_update, no_update, no_update, notify(
            f"No {description} functional groups found in building block {name}", "warning"
        )
    fgs = bb_data[i]["mol"]["functional_groups"] or []
    all_fgs = fgs + new_fgs
    bb_patch = Patch()
    bb_patch[i]["mol"]["functional_groups"] = all_fgs
    count = len(new_fgs)
    # Select the first of the new fgs
    return bb_patch, fg_options(all_fgs), str(len(fgs)), notify(
        f"Added {count} {description} functional group{'s' if count > 1 else ''} to building block {name}",
        "success",
    )


# Atom selection
@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("selected-bb", "data"),
    Input("fg-select", "value"),
    Input("bb-tabs", "value"),
    prevent_initial_call=True,
)
def reset_selected_atoms(selected_bb, selected_fg, tab):
    return None


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input({"type": "select-fg-atoms-button", "key": ALL}, "n_clicks"),
    State("fg-select", "value"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def select_fg_atoms(n_clicks, selected, selected_bb, bb_data):
    if not selected or not any(n_clicks):
        raise PreventUpdate
    # "atoms", "bonders", "deleters" or "placers"
    key = ctx.triggered_id["key"]
    return selected_bb_fgs(bb_data, selected_bb)[int(selected)][key]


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


# Functional group factory modal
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
    Output("fg-factory-image", "src"),
    Input("fg-string-input", "value"),
    Input("color-mode-toggle", "computedColorScheme"),
)
def draw_smarts(fg_string, color_mode):
    if fg_string:
        fg_rdkit = Chem.MolFromSmarts(fg_string)
        if fg_rdkit:
            return draw_png(fg_rdkit, 300, 300, color_mode)
    return ""


@callback(
     Output("fg-factory-image-card", "data-status"),
     Input("fg-factory-image", "src"),
)
def set_fg_factory_card_color(src):
    if src:
        return "primary"
    return "danger"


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
    Output("building-blocks", "data", allow_duplicate=True),
    Output("fg-select", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Output("fg-factory-select", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("add-fg-factory-save-button", "n_clicks"),
    State("building-blocks", "data"),
    State("selected-bb", "data"),
    State("fg-factory-select", "value"),
    State("fg-string-input", "value"),
    State("bonders-select", "value"),
    State("deleters-select", "value"),
    State("placers-select", "value"),
    prevent_initial_call=True,
)
def add_fg_factory(n_clicks, bb_data, selected_bb, fg_factory, fg_string, bonders, deleters, placers):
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
    new_fgs = mol_to_dict(new_mol)["functional_groups"] or []
    description = "ring amine" if fg_factory == "Ring amine factory" else f"SMARTS {fg_string}"
    bb_patch, options, selected_fg, notification = save_new_fgs(bb_data, selected_bb, new_fgs, description)
    return "add-fg-factory-modal", bb_patch, options, selected_fg, None, notification


# Single atom functional group modal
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


# Rendering
@callback(
    Output("bb-highlight-atom-mesh", "state"),
    Output("bb-highlight-atom-rep", "actor"),
    Input("selected-bb-atoms", "data"),
    Input("sphere-radius", "data"),
    Input("selected-bb", "data"),
    Input("building-blocks", "data"),
    Input("bb-tabs", "value"),
)
def render_fg_bb_selected_atoms(selected_atoms, sphere_radius, selected_bb, bb_data, tab):
    # Only highlight on the edit functional groups tab (the view is shared)
    if "selected-bb.data" in ctx.triggered_prop_ids or tab != "edit-fg":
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
