"""
Building Blocks Callbacks
=========================


Callbacks for editing and rendering the building blocks.

Sections:
    - Modal and tabs
    - Selection
    - View tab
    - Edit building block tab
    - Conformers
    - Buttons
    - Rendering
    - Hover
"""


from dash import (
    callback,
    clientside_callback,
    ctx,
    Input,
    Output,
    State,
    no_update,
    Patch,
)
from dash.exceptions import PreventUpdate
import time
from rdkit import Chem
from rdkit.Chem import AllChem
import atomlite
import numpy as np

from utils.graph_selection import (
    closest_vertex,
    closest_edge,
)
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
from utils.rdkit_drawing import draw_png
from components.notification import notify, update_notification


def apply_tab_edits(tab, bb_data, selected_bb, name, smiles, fgs):
    """
    Return `(new_bb_data, notifications)`: `bb_data` with the pending edits of
    `tab` applied (or None if there are no valid edits to apply), and a list of
    notifications describing the result (empty if there was nothing to report).
    """
    if tab not in ("edit-bb", "edit-fg") or not selected_bb:
        return None, []
    i = int(selected_bb)
    bb = bb_data[i]
    if tab == "edit-bb":
        if not name:
            return None, notify("Building block name cannot be empty, edits not saved", "warning")
        names = [b["name"] for b in bb_data]
        name_changed = name != names[i]
        if name_changed and name in names:
            # names must be unique
            return None, notify(f"Building block {name} already exists, edits not saved", "warning")
        mol_changed = canonical_smiles(smiles) != canonical_smiles(smiles_from_dict(bb["mol"]))
        if not name_changed and not mol_changed:
            return None, []
        new_bb = dict(bb)
        message = []
        if name_changed:
            new_bb["name"] = name
            message.append(f"Changed building block name to {name}")
        if mol_changed:
            new_bb["mol"] = mol_to_dict(smiles_to_mol(smiles)) if smiles else ""
            if smiles:
                message.append(f"Changed building block {name} SMILES to {smiles}")
            else:
                message.append(f"Removed molecule from building block {name}")
    else:
        if not bb["mol"]:
            return None, []  # no molecule to store functional groups on
        fgs = fgs or []
        old_fgs = bb["mol"]["functional_groups"]
        if fgs == old_fgs:
            return None, []
        new_bb = {**bb, "mol": {**bb["mol"], "functional_groups": fgs}}
        message = [f"Changed building block {bb['name']} functional groups"]
    new_bb_data = list(bb_data)
    new_bb_data[i] = new_bb
    return new_bb_data, notify("\n".join(message), "success")


# Modal and tabs
@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Output("bb-tabs", "value", allow_duplicate=True),
    Input("edit-bbs-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_bbs_modal(n_clicks):
    return "building-blocks-modal", "view"


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Output("mol-building-blocks", "data", allow_duplicate=True),
    Output("bb-modal-previous-state", "data"),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("bb-tabs", "value"),
    Input("bb-modal-stack", "state"),
    State("bb-name-input", "value"),
    State("bb-smiles-input", "value"),
    State("selected-bb-fgs", "data"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    State("bb-modal-previous-state", "data"),
    prevent_initial_call=True,
)
def save_on_exit(tab, stack_state, name, smiles, fgs, selected_bb, bb_data, previous):
    is_open = bool((stack_state or {}).get("building-blocks-modal", False))
    current = {"tab": tab, "open": is_open}
    if previous is None:
        # On page load save the building blocks to build the molecule
        return no_update, bb_data, current, no_update

    closed = previous["open"] and not is_open
    left_tab = previous["open"] and (closed or tab != previous["tab"])
    # Save the edits of the tab that was just left
    new_bb_data, notifications = (
        apply_tab_edits(previous["tab"], bb_data, selected_bb, name, smiles, fgs) if left_tab else (None, [])
    )
    # Closing the modal saves the building blocks to the molecule
    mol_bb_data = (new_bb_data or bb_data) if closed else no_update
    if closed:
        notifications = notifications + notify("Saved building blocks", "success")
    return new_bb_data or no_update, mol_bb_data, current, notifications or no_update


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Output("mol-building-blocks", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("save-bbs-button", "n_clicks"),
    State("bb-tabs", "value"),
    State("bb-name-input", "value"),
    State("bb-smiles-input", "value"),
    State("selected-bb-fgs", "data"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def save_bbs(n_clicks, tab, name, smiles, fgs, selected_bb, bb_data):
    # Save the current tab's edits, then save the building blocks to the molecule
    new_bb_data, notifications = apply_tab_edits(tab, bb_data, selected_bb, name, smiles, fgs)
    notifications = notifications + notify("Building blocks saved", "success")
    return new_bb_data or no_update, new_bb_data or bb_data, notifications


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Output("selected-bb", "data", allow_duplicate=True),
    Output("bb-name-input", "value", allow_duplicate=True),
    Output("bb-smiles-input", "value", allow_duplicate=True),
    Output("selected-bb-fgs", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("reset-bbs-button", "n_clicks"),
    State("mol-building-blocks", "data"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def reset_bbs(n_clicks, mol_bb_data, selected_bb, bb_data):
    # Discard every unsaved change (on any tab) by going back to the saved building blocks
    mol_bb_data = mol_bb_data or []
    mol_names = [bb["name"] for bb in mol_bb_data]
    names = [bb["name"] for bb in bb_data]
    selected = None
    if selected_bb:
        i = int(selected_bb)
        # Indices can shift between versions, so find the selection again by name
        if names[i] in mol_names:
            selected = str(mol_names.index(names[i]))
        # Unless it was renamed (its saved name is no longer used)
        elif i < len(mol_bb_data) and mol_names[i] not in names:
            selected = str(i)

    if selected is None:
        return mol_bb_data, None, "", "", [], None, notify("Reset building blocks", "success")
    bb = mol_bb_data[int(selected)]
    fgs = bb["mol"]["functional_groups"] if bb["mol"] else []
    return mol_bb_data, selected, bb["name"], smiles_from_dict(bb["mol"]), fgs, None, notify("Building blocks reset", "success")


@callback(
    Output("building-block-card", "style"),
    Input("bb-tabs", "value"),
)
def show_bb_view(tab):
    return {"display": "none"} if tab == "edit-bb" else {}


# Selection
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


# View tab
@callback(
   Output("building-blocks", "data", allow_duplicate=True),
   Output("selected-bb", "data", allow_duplicate=True),
   Output("bb-tabs", "value", allow_duplicate=True),
   Output("notifications", "sendNotifications", allow_duplicate=True),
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
    return bb_patch, str(len(bb_data)), "edit-bb", notify(f"Added building block {name}", "success")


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
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("delete-bb-button", "n_clicks"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def delete_bb(n_clicks, selected_bb, bb_data):
    bb_patch = Patch()
    del bb_patch[int(selected_bb)]
    return bb_patch, None, notify(f"Deleted building block {bb_data[int(selected_bb)]["name"]}", "success")


# Edit building block tab
@callback(
    Output("bb-name-input", "value", allow_duplicate=True),
    Input("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def set_name(selected_bb, bb_data):
    if selected_bb:
        return bb_data[int(selected_bb)]["name"]
    return ""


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


clientside_callback(
    """
    function(tab) {
        if (tab === "edit-bb") {
            // Wait for the panel to be shown before measuring
            requestAnimationFrame(() => window.stk_draw.resizeJsme("jsme-editor"));
        }
    }
    """,
    Input("bb-tabs", "value"),
    prevent_initial_call=True,
)


clientside_callback(
    """
    function(smiles) {
        if (!smiles) {
            // Wait for dash_bio.Jsme to receive the new SMILES
            requestAnimationFrame(() => window.stk_draw.clearJsmeIfEmpty("jsme-editor"));
        }
    }
    """,
    Input("jsme-editor", "smiles"),
    prevent_initial_call=True,
)


# Conformers
@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("random-seed", "data", allow_duplicate=True),
    Input("new-conformer-button", "n_clicks"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    State("random-seed", "data"),
    State("last-notification", "data"),
    prevent_initial_call=True,
)
def new_conformer(n_clicks, selected_bb, bb_data, random_seed, last_notification):
    if not selected_bb:
        raise PreventUpdate
    i = int(selected_bb)
    if not bb_data[i]["mol"]:
        raise PreventUpdate  # no atoms to generate a conformer for
    rdkit_mol = rdkit_mol_from_dict(bb_data[i]["mol"])
    Chem.SanitizeMol(rdkit_mol)

    # TODO: change this from stk code
    params = AllChem.ETKDGv2()
    params.randomSeed = random_seed
    if AllChem.EmbedMolecule(rdkit_mol, params) == -1:
        raise RuntimeError(
            f"Embedding with seed value of {random_seed} failed."
        )
    AllChem.Kekulize(rdkit_mol)

    bb_patch = Patch()
    bb_patch[i]["mol"]["atomlite"] = atomlite.json_from_rdkit(rdkit_mol)

    message = f"Generated new conformer for building block {bb_data[i]["name"]}"
    if last_notification and message in last_notification["message"]:
        split = last_notification["message"].split("(")
        if len(split) <= 1:
            count = 1
        else:
            count = int(split[1].strip("x)"))
        count += 1
        message += f" (x{count})"
        notification = update_notification(
            notification=last_notification,
            message=message,
            color="success"
        )
    else:
        notification = notify(f"Generated new conformer for building block {bb_data[i]["name"]}", "success")

    return (
        bb_patch,
        notification,
        random_seed + 1
    )


@callback(
    Output("random-seed", "data", allow_duplicate=True),
    Input("selected-bb", "data"),
    prevent_initial_call=True,
)
def reset_random_seed(selected_bb):
    return 0


# Buttons
@callback(
    Output("delete-bb-button", "disabled"),
    Output("edit-bb-tab", "disabled"),
    Output("edit-fgs-tooltip", "label"),
    Output("new-conformer-tooltip", "label"),
    Input("selected-bb", "data"),
)
def enable_edit_bb_buttons(selected):
    if selected:
        return False, False, "Add atoms to building block to edit functional groups", "Add atoms to building block to generate new conformer"
    return True, True, "Select building block to edit functional groups", "Select building block to generate new conformer"


@callback(
    Output("edit-fg-tab", "disabled"),
    Output("new-conformer-button", "disabled"),
    Input("building-block-card", "data-status"),
)
def enable_bb_mol_buttons(card_color):
    # Only enabled when the building block has atoms
    if card_color == "primary":
        return False, False
    return True, True


@callback(
    Output("delete-bb-tooltip", "disabled"),
    Output("edit-bb-tooltip", "disabled"),
    Output("edit-fgs-tooltip", "disabled"),
    Output("new-conformer-tooltip", "disabled"),
    Input("delete-bb-button", "disabled"),
    Input("edit-bb-tab", "disabled"),
    Input("edit-fg-tab", "disabled"),
    Input("new-conformer-button", "disabled"),
)
def enable_edit_bb_tooltips(*disabled):
    return [not d for d in disabled]


# Rendering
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
    bb_atomlite = bb_mol_data["atomlite"] if bb_mol_data else None
    # Renames and functional group saves don't change what is drawn
    if ctx.triggered_id == "building-blocks" and bb_atomlite == rendered_atomlite:
        raise PreventUpdate
    # Keep the camera when only the atom colors change
    reset = no_update if ctx.triggered_id == "color-mode-switch" else time.time()
    if bb_mol_data:
        bb = mol_from_dict(bb_mol_data)
        return (
            bonds_mesh_state(bb, sphere_radius * 3, tube_radius * 3, color_mode_switch),
            atoms_mesh_state(bb, sphere_radius * 3, color_mode_switch),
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
    Input("color-mode-switch", "checked"),
)
def draw_bb(selected_bb, bb_data, color_mode_switch):
    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            src = draw_png(rdkit_mol_from_dict(bb_mol_data), 500, 300, color_mode_switch)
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


# Hover
@callback(
    Output("building-block-tooltip", "label"),
    Output("building-block-tooltip", "disabled"),
    Input("building-block-view", "hoverInfo"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def hover_bb(info, selected_bb, bb_data):
    if not info or "representationId" not in info:
        return "", True

    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            mol = mol_from_dict(bb_mol_data)

            point = np.array(info["worldPosition"])
            atoms = {atom.get_id(): atom for atom in mol.get_atoms()}
            atom_ids = np.array(list(atoms.keys()))
            atom_positions = mol.get_position_matrix()

            if info["representationId"] in ("bb-atoms-rep", "bb-highlight-atom-rep"):
                # Select index of the atom closest to the mouse click position
                atom_id = int(closest_vertex(point, atom_ids, atom_positions))
                atom = atoms[atom_id]
                x, y, z = atom_positions[atom_id]
                return (
                    f"Atom {atom_id}: {atom.__class__.__name__} at ({x:.2f}, {y:.2f}, {z:.2f})",
                    False
                )

            if info["representationId"] in ("bb-bonds-rep"):
                bonds = {}
                for bond in mol.get_bonds():
                    atom1 = bond.get_atom1().get_id()
                    atom2 = bond.get_atom2().get_id()
                    bonds[(atom1, atom2)] = bond
                bond_atom_ids = np.array(list(bonds.keys()))

                (atom1_id, atom2_id) = closest_edge(
                    point, atom_ids, atom_positions, bond_atom_ids
                )
                atom1_id, atom2_id = sorted((int(atom1_id), int(atom2_id)))
                bond = bonds.get((atom1_id, atom2_id)) or bonds.get(
                    (atom2_id, atom1_id)
                )
                element1 = atoms[atom1_id].__class__.__name__
                element2 = atoms[atom2_id].__class__.__name__
                order = bond.get_order() if bond is not None else "?"
                return (
                    f"Bond between atom {atom1_id} ({element1}) and atom {atom2_id} ({element2}) with order {order}",
                    False
                )

    return "", True
