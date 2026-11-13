"""
Building Block Editing Callbacks
================================


Callbacks for adding, deleting and editing building blocks.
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
from stk_utils.stk_dict import (
    mol_to_dict,
    smiles_to_mol,
    smiles_from_dict,
    canonical_smiles,
)
from stk_utils.building_blocks import unique_bb_name
from components.common.notification import notify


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


# Edits (applied as each input is completed)
@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Output("bb-name-input", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("bb-name-input", "value"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def save_bb_name(name, selected_bb, bb_data):
    if not selected_bb:
        raise PreventUpdate
    i = int(selected_bb)
    old_name = bb_data[i]["name"]
    if name == old_name:
        raise PreventUpdate  # set from the building block, not changed by the user
    if not name:
        return no_update, old_name, notify("Building block name cannot be empty", "warning")
    if name in [bb["name"] for bb in bb_data]:
        # names must be unique
        return no_update, old_name, notify(f"Building block {name} already exists", "warning")
    bb_patch = Patch()
    bb_patch[i]["name"] = name
    return bb_patch, no_update, notify(f"Renamed building block {old_name} to {name}", "success")


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    # Typed SMILES save on enter or blur. JSME edits only update the input's
    # value, so they save when leaving the edit tab or closing the modal.
    Input("bb-smiles-input", "n_submit"),
    Input("bb-smiles-input", "n_blur"),
    Input("bb-tabs", "value"),
    Input("bb-modal-stack", "state"),
    State("bb-smiles-input", "value"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def save_bb_smiles(n_submit, n_blur, tab, stack_state, smiles, selected_bb, bb_data):
    if not selected_bb:
        raise PreventUpdate
    i = int(selected_bb)
    bb = bb_data[i]
    try:
        unchanged = canonical_smiles(smiles) == canonical_smiles(smiles_from_dict(bb["mol"]))
        if not unchanged:
            mol = mol_to_dict(smiles_to_mol(smiles)) if smiles else ""
    except Exception:
        return no_update, notify(f"Invalid SMILES {smiles}", "warning")
    if unchanged:
        raise PreventUpdate  # same molecule (e.g. set from the building block)
    bb_patch = Patch()
    bb_patch[i]["mol"] = mol
    if smiles:
        message = f"Changed building block {bb['name']} SMILES to {smiles}"
    else:
        message = f"Removed molecule from building block {bb['name']}"
    return bb_patch, notify(message, "success")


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
