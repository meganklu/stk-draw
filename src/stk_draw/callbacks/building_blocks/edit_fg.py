"""
Edit Functional Group Callbacks
===============================


Callbacks for the modal that edits the atoms, bonders, deleters and placers
of a functional group.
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
from stk_utils.atom_labels import stk_atom_options
from stk_utils.building_blocks import SOURCE_FILE, bb_source
from stk_utils.functional_group import GENERIC_TYPE
from stk_utils.stk_dict import mol_from_dict, rdkit_mol_from_dict
from utils.rdkit_drawing import draw_image
from components.common.notification import notify

from callbacks.building_blocks.functional_groups import selected_bb_fgs


def _keys(id_list):
    """Functional group keys ("atoms", ...) of pattern-matched ids in order."""
    return [item["id"]["key"] for item in id_list]


# Keys whose atoms must also be in the functional group's atoms
ROLE_KEYS = ("bonders", "deleters", "placers")


def _select_id(key):
    return {"type": "fg-edit-select", "key": key}


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Output({"type": "fg-edit-select", "key": ALL}, "data", allow_duplicate=True),
    Output({"type": "fg-edit-select", "key": ALL}, "value", allow_duplicate=True),
    Input("fg-edit-button", "n_clicks"),
    State("fg-select", "value"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def open_edit_fg_modal(n_clicks, selected_fg, selected_bb, bb_data):
    if not selected_fg or not selected_bb:
        raise PreventUpdate
    bb_mol_data = bb_data[int(selected_bb)]["mol"]
    options = stk_atom_options(mol_from_dict(bb_mol_data))
    fg = selected_bb_fgs(bb_data, selected_bb)[int(selected_fg)]
    keys = _keys(ctx.outputs_list[1])
    return (
        "fg-edit-modal",
        [options] * len(keys),
        [[str(i) for i in fg[key]] for key in keys],
    )


@callback(
    Output(_select_id("atoms"), "value", allow_duplicate=True),
    *[Output(_select_id(key), "value", allow_duplicate=True) for key in ROLE_KEYS],
    Input(_select_id("atoms"), "value"),
    *[Input(_select_id(key), "value") for key in ROLE_KEYS],
    prevent_initial_call=True,
)
def keep_roles_in_atoms(atoms, *role_values):
    """
    Bonders, deleters and placers must be atoms of the functional group.
    Atoms selected as one of them are added to the atoms, and atoms removed
    from the atoms are removed from them.
    """
    atoms = list(atoms or [])
    role_values = [list(value or []) for value in role_values]
    # Only the atoms changed
    if len(ctx.triggered) == 1 and ctx.triggered_id == _select_id("atoms"):
        kept = [[i for i in value if i in atoms] for value in role_values]
        return no_update, *[
            no_update if k == value else k for k, value in zip(kept, role_values)
        ]
    missing = [i for value in role_values for i in value if i not in atoms]
    if not missing:
        raise PreventUpdate
    # dict.fromkeys drops repeats while keeping the order
    return atoms + list(dict.fromkeys(missing)), *[no_update] * len(ROLE_KEYS)


@callback(
    Output("fg-edit-image", "src"),
    Input({"type": "fg-edit-select", "key": ALL}, "value"),
    Input({"type": "fg-edit-highlight-switch", "key": ALL}, "checked"),
    Input("bb-selected", "data"),
    Input("bbs", "data"),
    Input("color-mode-toggle", "computedColorScheme"),
)
def draw_edit_fg(values, highlighted, selected_bb, bb_data, color_mode):
    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            value_keys = _keys(ctx.inputs_list[0])
            checked = dict(zip(_keys(ctx.inputs_list[1]), highlighted))
            highlights = {
                key: [int(i) for i in value or []]
                for key, value in zip(value_keys, values)
                if checked.get(key)
            }
            return draw_image(
                rdkit_mol_from_dict(bb_mol_data),
                1000,
                600,
                color_mode,
                add_atom_indices=True,
                highlights=highlights,
                keep_geometry=bb_source(bb_data[int(selected_bb)]) == SOURCE_FILE,
            )
    return None


@callback(
    Output("fg-edit-image-card", "data-status"),
    Input("fg-edit-image", "src"),
)
def set_edit_fg_card_color(src):
    if src:
        return "primary"
    return "danger"


@callback(
    Output("fg-edit-save-button", "disabled"),
    Output("fg-edit-save-tooltip", "label"),
    Input({"type": "fg-edit-select", "key": ALL}, "value"),
)
def enable_save_fg_button(values):
    selected = dict(zip(_keys(ctx.inputs_list[0]), values))
    if selected.get("atoms") and selected.get("bonders"):
        return False, no_update
    if selected.get("atoms"):
        return True, "Select bonders to save functional group"
    if selected.get("bonders"):
        return True, "Select atoms to save functional group"
    return True, "Select atoms and bonders to save functional group"


@callback(
    Output("fg-edit-save-tooltip", "disabled"),
    Input("fg-edit-save-button", "disabled"),
)
def enable_save_fg_tooltip(disabled):
    return not disabled


@callback(
    Output("bb-modal-stack", "close", allow_duplicate=True),
    Output("bbs", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("fg-edit-save-button", "n_clicks"),
    State({"type": "fg-edit-select", "key": ALL}, "value"),
    State("fg-select", "value"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def save_edit_fg(n_clicks, values, selected_fg, selected_bb, bb_data):
    if not selected_fg or not selected_bb:
        raise PreventUpdate
    i = int(selected_bb)
    fg = selected_bb_fgs(bb_data, selected_bb)[int(selected_fg)]
    bb_patch = Patch()
    fg_patch = bb_patch[i]["mol"]["functional_groups"][int(selected_fg)]
    for key, value in zip(_keys(ctx.states_list[0]), values):
        atom_ids = [int(atom_id) for atom_id in value or []]
        fg_patch[key] = atom_ids
        if key in ("bonders", "deleters") and set(atom_ids) != set(fg[key]):
            # The type's bond order may work for the new bonders and deleters
            fg_patch["type"] = GENERIC_TYPE
    return "fg-edit-modal", bb_patch, notify(
        f"Edited functional group {selected_fg} of building block {bb_data[i]['name']}",
        "success",
        duration=3000,
    )
