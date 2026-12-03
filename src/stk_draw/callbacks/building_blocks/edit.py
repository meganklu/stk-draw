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
    ClientsideFunction,
)
from dash.exceptions import PreventUpdate
from stk_utils.stk_dict import (
    mol_to_dict,
    smiles_to_mol,
    smiles_to_molblock,
    smiles_from_dict,
    canonical_smiles,
)
from stk_utils.building_blocks import unique_bb_name, bb_source, SOURCE_EDITOR, SOURCE_FILE
from components.common.notification import notify


@callback(
   Output("bbs", "data", allow_duplicate=True),
   Output("bb-selected", "data", allow_duplicate=True),
   Output("bb-tabs", "value", allow_duplicate=True),
   Output("notifications", "sendNotifications", allow_duplicate=True),
   Input("bb-add-button", "n_clicks"),
   State("bbs", "data"),
   prevent_initial_call=True,
)
def add_new_bb(n_clicks, bb_data):
    name = unique_bb_name(bb_data)
    new_bb = {
        "name": name,
        "mol":  "",
        "active": False,
        "source": SOURCE_EDITOR,
    }
    bb_patch = Patch()
    bb_patch.append(new_bb)
    return bb_patch, str(len(bb_data)), "edit-bb", notify(f"Added building block {name}", "success", duration=3000)


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Output("bb-add-button", "n_clicks"),
    Input("bb-menu-add-button", "n_clicks"),
    State("bb-add-button", "n_clicks"),
    prevent_initial_call=True,
)
def menu_add_new_bb(menu_n_clicks, n_clicks):
    return "bb-modal", n_clicks + 1


def reassign_vertices(graph_data: dict, old_name: str, new_name: str | None):
    """
    Patch the graph's vertices assigned to building block old_name to be
    assigned to new_name (None to unassign).

    Returns:
        The graph Patch (no_update if no vertex was assigned to old_name).
    """
    graph_patch = Patch()
    changed = False
    for i, vertex in enumerate(graph_data["vertices"]):
        if vertex.get("building_block") == old_name:
            graph_patch["vertices"][i]["building_block"] = new_name
            changed = True
    return graph_patch if changed else no_update


def reassign_stashed_vertices(graphs: dict, old_name: str, new_name: str | None):
    """
    reassign_vertices for the other topology types' graphs (the "graphs"
    store), since building blocks are shared by every graph.

    Returns:
        The "graphs" Patch (no_update if no vertex was assigned to old_name).
    """
    graphs_patch = Patch()
    changed = False
    for graph_type, graph_data in graphs.items():
        for i, vertex in enumerate(graph_data["vertices"]):
            if vertex.get("building_block") == old_name:
                graphs_patch[graph_type]["vertices"][i]["building_block"] = new_name
                changed = True
    return graphs_patch if changed else no_update


@callback(
    Output("bbs", "data", allow_duplicate=True),
    Output("graph", "data", allow_duplicate=True),
    Output("graphs", "data", allow_duplicate=True),
    Output("bb-selected", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("bb-delete-button", "n_clicks"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    State("graph", "data"),
    State("graphs", "data"),
    prevent_initial_call=True,
)
def delete_bb(n_clicks, selected_bb, bb_data, graph_data, graphs):
    name = bb_data[int(selected_bb)]["name"]
    bb_patch = Patch()
    del bb_patch[int(selected_bb)]
    return (
        bb_patch,
        reassign_vertices(graph_data, name, None),
        reassign_stashed_vertices(graphs, name, None),
        None,
        notify(f"Deleted building block {name}", "success", duration=3000),
    )


# Edits (applied as each input is completed)
@callback(
    Output("bbs", "data", allow_duplicate=True),
    Output("graph", "data", allow_duplicate=True),
    Output("graphs", "data", allow_duplicate=True),
    Output("bb-name-input", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("bb-name-input", "value"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    State("graph", "data"),
    State("graphs", "data"),
    prevent_initial_call=True,
)
def save_bb_name(name, selected_bb, bb_data, graph_data, graphs):
    if not selected_bb:
        raise PreventUpdate
    i = int(selected_bb)
    old_name = bb_data[i]["name"]
    if name == old_name:
        raise PreventUpdate  # set from the building block, not changed by the user
    if not name:
        return no_update, no_update, no_update, old_name, notify("Building block name cannot be empty", "warning", duration=4000)
    if name in [bb["name"] for bb in bb_data]:
        # names must be unique
        return no_update, no_update, no_update, old_name, notify(f"Building block {name} already exists", "warning", duration=4000)
    bb_patch = Patch()
    bb_patch[i]["name"] = name
    return (
        bb_patch,
        reassign_vertices(graph_data, old_name, name),
        reassign_stashed_vertices(graphs, old_name, name),
        no_update,
        notify(f"Renamed building block {old_name} to {name}", "success", duration=3000),
    )


@callback(
    Output("bbs", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    # Typed SMILES save on enter or blur. Editor edits only update the input's
    # value, so they save when leaving the edit tab or closing the modal.
    Input("bb-smiles-input", "n_submit"),
    Input("bb-smiles-input", "n_blur"),
    Input("bb-tabs", "value"),
    Input("bb-modal-stack", "state"),
    State("bb-smiles-input", "value"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def save_bb_smiles(n_submit, n_blur, tab, stack_state, smiles, selected_bb, bb_data):
    if not selected_bb:
        raise PreventUpdate
    if ctx.triggered_id == "bb-tabs" and tab == "edit-bb":
        # Opening the edit tab, possibly with a new selection (e.g. adding a
        # building block) whose SMILES input has not been set yet
        raise PreventUpdate
    i = int(selected_bb)
    bb = bb_data[i]
    if bb_source(bb) == SOURCE_FILE:
        # The SMILES input and editor are hidden
        # Saving SMILES would rebuild the molecule and lose its geometry
        raise PreventUpdate
    try:
        unchanged = canonical_smiles(smiles) == canonical_smiles(smiles_from_dict(bb["mol"]))
        if not unchanged:
            mol = mol_to_dict(smiles_to_mol(smiles)) if smiles else ""
    except Exception:
        return no_update, notify(f"Invalid SMILES {smiles}", "warning", duration=4000)
    if unchanged:
        raise PreventUpdate  # same molecule (e.g. set from the building block)
    bb_patch = Patch()
    bb_patch[i]["mol"] = mol
    if not mol:
        bb_patch[i]["active"] = False
    elif not bb["mol"]:
        bb_patch[i]["active"] = True
    if smiles:
        message = f"Changed building block {bb['name']} SMILES to {smiles}"
    else:
        message = f"Removed molecule from building block {bb['name']}"
    return bb_patch, notify(message, "success", duration=3000)


@callback(
    Output("bb-name-input", "value", allow_duplicate=True),
    Input("bb-selected", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def set_bb_name_input(selected_bb, bb_data):
    if selected_bb:
        return bb_data[int(selected_bb)]["name"]
    return ""


@callback(
    Output("bb-smiles-input", "value", allow_duplicate=True),
    Input("bb-selected", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def set_bb_smiles_input(selected_bb, bb_data):
    if selected_bb:
        smiles = smiles_from_dict(bb_data[int(selected_bb)]["mol"])
        return smiles
    return ""


@callback(
    Output("bb-smiles-input", "value", allow_duplicate=True),
    Output("bb-molecule-editor-load", "data"),
    Input("bb-smiles-input", "value"),
    Input("bb-molecule-editor-smiles", "data"),
    prevent_initial_call=True,
)
def sync_smiles(input, editor):
    """Show typed SMILES in the editor, and editor drawings in the SMILES
    input."""
    if ctx.triggered_id == "bb-molecule-editor-smiles":
        try:
            unchanged = canonical_smiles(editor) == canonical_smiles(input)
        except Exception:
            unchanged = False  # invalid SMILES are reported when saved
        if unchanged:
            raise PreventUpdate  # keep the SMILES as typed
        return editor, no_update
    if not input:
        return no_update, ""
    try:
        return no_update, smiles_to_molblock(input)
    except Exception:
        raise PreventUpdate  # invalid SMILES are reported when saved


clientside_callback(
    ClientsideFunction(namespace="molecule_editor", function_name="load"),
    Input("bb-molecule-editor-load", "data"),
    State("bb-molecule-editor", "id"),
    prevent_initial_call=True,
)


# Kekule lays out the editor from its size
# Create or resize it when it is shown
clientside_callback(
    ClientsideFunction(namespace="molecule_editor", function_name="show"),
    Input("bb-tabs", "value"),
    Input("bb-editor", "style"),
    Input("bb-modal-stack", "state"),
    State("bb-molecule-editor", "id"),
)


clientside_callback(
    ClientsideFunction(namespace="molecule_editor", function_name="recolor"),
    Input("color-mode-toggle", "computedColorScheme"),
    State("bb-molecule-editor", "id"),
)


@callback(
    Output("bb-delete-button", "disabled"),
    Output("bb-edit-tab", "disabled"),
    Output("fg-edit-tab-tooltip", "label"),
    Output("bb-new-conformer-tooltip", "label"),
    Input("bb-selected", "data"),
)
def enable_edit_bb_buttons(selected):
    if selected:
        return False, False, "Add atoms to building block to edit functional groups", "Add atoms to building block to generate new conformer"
    return True, True, "Select building block to edit functional groups", "Select building block to generate new conformer"


@callback(
    Output("fg-edit-tab", "disabled"),
    Output("bb-new-conformer-button", "disabled"),
    Input("bb-view-card", "data-status"),
    Input("bb-smiles-input", "value"),
)
def enable_bb_mol_buttons(card_color, smiles):
    # Only enabled when the building block has atoms
    # (determined using card color or SMILES input;
    # SMILES input may not be saved yet)
    has_atoms = card_color == "primary"
    return not (has_atoms or smiles), not has_atoms


@callback(
    Output("bb-delete-tooltip", "disabled"),
    Output("bb-edit-tab-tooltip", "disabled"),
    Output("fg-edit-tab-tooltip", "disabled"),
    Output("bb-new-conformer-tooltip", "disabled"),
    Input("bb-delete-button", "disabled"),
    Input("bb-edit-tab", "disabled"),
    Input("fg-edit-tab", "disabled"),
    Input("bb-new-conformer-button", "disabled"),
)
def enable_edit_bb_tooltips(*disabled):
    return [not d for d in disabled]


@callback(
    Output("bb-source-select", "value", allow_duplicate=True),
    Input("bb-selected", "data"),
    Input("bbs", "data"),
    prevent_initial_call=True,
)
def set_bb_source_select(selected_bb, bb_data):
    if not selected_bb:
        raise PreventUpdate
    return bb_source(bb_data[int(selected_bb)])


@callback(
    Output("bbs", "data", allow_duplicate=True),
    Output("bb-source-select", "value", allow_duplicate=True),
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("bb-source-select", "value"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def change_bb_source(source, selected_bb, bb_data):
    if not selected_bb:
        raise PreventUpdate
    i = int(selected_bb)
    bb = bb_data[i]
    if source == bb_source(bb):
        # Set from the building block, not changed by the user
        raise PreventUpdate
    if bb_source(bb) == SOURCE_FILE and source == SOURCE_EDITOR and bb["mol"]:
        # Editing rebuilds the molecule from SMILES, so confirm first and
        # keep the select on file until confirmed
        return no_update, SOURCE_FILE, "bb-source-confirm-modal", no_update
    bb_patch = Patch()
    bb_patch[i]["source"] = source
    return (
        bb_patch,
        no_update,
        no_update,
        notify(f"Set building block {bb['name']} source to {source}", "success", duration=3000),
    )


@callback(
    Output("bbs", "data", allow_duplicate=True),
    Output("bb-modal-stack", "close", allow_duplicate=True),
    Output("bb-smiles-input", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("bb-source-confirm-button", "n_clicks"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def confirm_bb_source_editor(n_clicks, selected_bb, bb_data):
    if not n_clicks or not selected_bb:
        raise PreventUpdate
    i = int(selected_bb)
    bb_patch = Patch()
    bb_patch[i]["source"] = SOURCE_EDITOR
    return (
        bb_patch,
        "bb-source-confirm-modal",
        # The SMILES input is only set on selection, so it may be from
        # before the molecule was opened from a file
        smiles_from_dict(bb_data[i]["mol"]),
        notify(f"Set building block {bb_data[i]['name']} source to {SOURCE_EDITOR}", "success", duration=3000),
    )


@callback(
    Output("bb-modal-stack", "close", allow_duplicate=True),
    Input("bb-source-confirm-cancel-button", "n_clicks"),
    prevent_initial_call=True,
)
def cancel_bb_source_editor(n_clicks):
    return "bb-source-confirm-modal"


@callback(
    Output("bb-editor", "style"),
    Output("bb-file-panel", "style"),
    Output("bb-view-card", "style"),
    Output({"type": "bb-upload", "index": "bb-drop"}, "disabled"),
    Output({"type": "bb-upload", "index": "bb-drop"}, "className"),
    Input("bb-tabs", "value"),
    Input("bb-source-select", "value"),
    Input("bb-selected", "data"),
    Input("bbs", "data"),
)
def show_bb_source(tab, source, selected_bb, bb_data):
    """The edit building block tab shows the SMILES input and editor when the
    source is the editor, and the open from file button, view and drop zone
    when it is a file. The other tabs always show the view."""
    hidden = {"display": "none"}
    from_file = source == SOURCE_FILE
    editing_file = tab == "edit-bb" and from_file
    if not editing_file:
        drop_class = "bb-drop-zone bb-drop-disabled"
    elif selected_bb and not bb_data[int(selected_bb)]["mol"]:
        # Empty molecule
        # Show the drop overlay
        drop_class = "bb-drop-zone bb-drop-active"
    else:
        drop_class = "bb-drop-zone"
    return (
        hidden if from_file else {},
        {"marginBottom": "var(--mantine-spacing-xs)"} if from_file else hidden,
        hidden if tab == "edit-bb" and not from_file else {},
        not editing_file,
        drop_class,
    )
