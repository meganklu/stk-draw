"""
Save Callbacks
==============


Callbacks for the save modal, opened by the rail's save button (and ⌘S). The
parts of the workspace the user selects are saved in one workspace file (see
workspace/file.py).
"""

from dash import (
    callback,
    ctx,
    Input,
    Output,
    State,
)
from dash.exceptions import PreventUpdate
import dash_mantine_components as dmc
import json

from components.common.notification import notify
from stk_utils.building_blocks import bb_colors, used_bb_names
from workspace.file import (
    BUILDING_BLOCKS,
    GRAPH,
    MOLECULE,
    workspace_file,
    workspace_filename,
    workspace_noun,
)


def has_graph(graph_data) -> bool:
    """Whether the graph has anything to save."""
    return bool(graph_data and graph_data["type"] and graph_data["vertices"])


def selected_parts(graph_checked, selected_bbs, mol_checked) -> list[str]:
    """The workspace parts selected in the modal, in file order."""
    return [
        part
        for part, selected in (
            (GRAPH, graph_checked),
            (BUILDING_BLOCKS, selected_bbs),
            (MOLECULE, mol_checked),
        )
        if selected
    ]


@callback(
    Output("save-modal", "opened", allow_duplicate=True),
    Output("save-graph-checkbox", "checked"),
    Output("save-graph-checkbox", "disabled"),
    Output("save-bb-checkboxes", "children"),
    Output("save-bbs", "value", allow_duplicate=True),
    Output("save-bbs-checkbox", "disabled"),
    Output("save-mol-checkbox", "checked"),
    Output("save-mol-checkbox", "disabled"),
    Input("rail-save-button", "n_clicks"),
    State("graph", "data"),
    State("bbs", "data"),
    State("mol", "data"),
    prevent_initial_call=True,
)
def open_save_modal(n_clicks, graph_data, bb_data, mol_data):
    """Offer the graph, a checkbox per building block and the molecule.
    Everything there is starts selected."""
    graph = has_graph(graph_data)
    names = [bb["name"] for bb in bb_data or []]
    mol = bool(mol_data)
    return (
        True,
        graph,
        not graph,
        [dmc.Checkbox(value=name, label=name) for name in names],
        names,
        not names,
        mol,
        not mol,
    )


@callback(
    Output("save-bbs", "value", allow_duplicate=True),
    Output("save-bbs-checkbox", "checked"),
    Output("save-bbs-checkbox", "indeterminate"),
    Output("save-graph-checkbox", "checked", allow_duplicate=True),
    Output("save-mol-checkbox", "checked", allow_duplicate=True),
    Input("save-bbs-checkbox", "checked"),
    Input("save-bbs", "value"),
    Input("save-graph-checkbox", "checked"),
    Input("save-mol-checkbox", "checked"),
    State("graph", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def sync_save_selection(
    all_checked, selected, graph_checked, mol_checked, graph_data, bb_data
):
    """Adjust the checkboxes so they only ever describe something that can
    be opened later.

    The "Building blocks" checkbox selects or clears every building block,
    and shows whether all or only some are selected. A molecule only opens
    with the graph and building blocks it was built from, so checking it
    also checks those, and unchecking any of them unchecks it.
    """
    names = [bb["name"] for bb in bb_data or []]
    selected = list(selected or [])
    if ctx.triggered_id == "save-bbs-checkbox":
        selected = names if all_checked else []

    used = used_bb_names(bb_data, graph_data) if has_graph(graph_data) else []
    if ctx.triggered_id == "save-mol-checkbox" and mol_checked:
        graph_checked = True
        selected += [name for name in used if name not in selected]
    elif mol_checked and not (
        graph_checked and all(name in selected for name in used)
    ):
        mol_checked = False

    # In library order
    selected = [name for name in names if name in selected]
    count = len(selected)
    every = bool(names) and count == len(names)
    return selected, every, 0 < count < len(names), graph_checked, mol_checked


@callback(
    Output("save-button", "disabled"),
    Output("save-button", "children"),
    Output("save-tooltip", "disabled"),
    Input("save-graph-checkbox", "checked"),
    Input("save-bbs", "value"),
    Input("save-mol-checkbox", "checked"),
)
def show_save_button(graph_checked, selected_bbs, mol_checked):
    """Name what the file will hold."""
    parts = selected_parts(graph_checked, selected_bbs, mol_checked)
    if not parts:
        return True, "Save", False
    return False, f"Save {workspace_noun(parts)} (.json)", True


@callback(
    Output("save-download", "data"),
    Output("save-modal", "opened", allow_duplicate=True),
    Input("save-button", "n_clicks"),
    State("save-graph-checkbox", "checked"),
    State("save-bbs", "value"),
    State("save-mol-checkbox", "checked"),
    State("graph", "data"),
    State("bbs", "data"),
    State("bb-colors", "data"),
    State("bb-unassigned-color", "data"),
    State("mol", "data"),
    prevent_initial_call=True,
)
def save(
    n_clicks,
    graph_checked,
    selected_bbs,
    mol_checked,
    graph_data,
    bb_data,
    color_data,
    unassigned_color,
    mol_data,
):
    graph_checked = graph_checked and has_graph(graph_data)
    # A molecule is saved with its graph (sync_save_selection)
    mol_checked = mol_checked and graph_checked and bool(mol_data)
    selected_bbs = selected_bbs or []
    parts = selected_parts(graph_checked, selected_bbs, mol_checked)
    if not n_clicks or not parts:
        raise PreventUpdate

    workspace = workspace_file(
        graph_data=graph_data if graph_checked else None,
        bb_data=(
            [bb for bb in bb_data or [] if bb["name"] in selected_bbs]
            if selected_bbs
            else None
        ),
        colors=bb_colors(bb_data, color_data, unassigned_color),
        mol_data=mol_data if mol_checked else None,
    )
    return (
        dict(
            content=json.dumps(workspace, indent=4),
            filename=workspace_filename(graph_data["name"], parts),
        ),
        False,
    )


@callback(
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("save-download", "data"),
    prevent_initial_call=True,
)
def save_message(save_data):
    return notify(
        f"Saved to file {save_data['filename']}",
        "success",
        duration=3000,
    )
