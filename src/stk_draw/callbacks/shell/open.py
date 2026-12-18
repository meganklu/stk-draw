"""
Open Callbacks
==============


Callbacks for opening a workspace file (see workspace/file.py) with the
rail's open button, ⌘O, or by dropping it on the workspace. A file holding just a
topology graph opens straight away. Otherwise the open modal offers its
parts and how its building blocks join the library (workspace/merge.py).
"""

import base64

from dash import (
    ALL,
    Input,
    Output,
    State,
    callback,
    ctx,
    no_update,
)
from dash.exceptions import PreventUpdate
import dash_mantine_components as dmc

from components.common.notification import alert, notify
from stk_utils.building_blocks import used_bb_names
from topology_graph.topology_graph import TopologyGraph
from utils.text import join_words
from topology_types.registry import (
    TOPOLOGY_TYPES,
    topology_type_from_path,
    topology_type_path,
)
from workspace.file import (
    BUILDING_BLOCKS,
    GRAPH,
    MOLECULE,
    PARTS,
    read_workspace,
    workspace_parts,
)
from workspace.merge import (
    ADD,
    REPLACE_EXISTING,
    SKIP,
    conflicting_names,
    merge_building_blocks,
    reassign,
)


SHOWN = {}
HIDDEN = {"display": "none"}


def file_graph(workspace: dict, page_type: str | None) -> dict:
    """The file's graph as stored by the "graph" store. A graph without a
    type (saved before graphs had types) is of the open type.

    Raises:
        ValueError: Not a topology graph of a known type.
    """
    graph_data = dict(workspace[GRAPH])
    graph_data["type"] = graph_data.get("type") or page_type
    if graph_data["type"] not in TOPOLOGY_TYPES:
        raise ValueError(f"Unknown topology type {graph_data['type']}")
    return TopologyGraph.from_dict(graph_data).to_dict()


def opened_bb_names(workspace: dict) -> list[str]:
    return [bb["name"] for bb in workspace.get(BUILDING_BLOCKS) or []]


def mol_bb_names(workspace: dict) -> list[str]:
    """The file's building blocks its molecule was built from."""
    if GRAPH not in workspace:
        return []
    return used_bb_names(workspace.get(BUILDING_BLOCKS) or [], workspace[GRAPH])


def can_open_mol(workspace, graph_checked, selected_bbs, mode, conflict, bb_data):
    """A molecule opens with the graph and the building blocks it was built
    from, so not when one of them is kept from the library instead."""
    if MOLECULE not in workspace or not graph_checked:
        return False
    needed = mol_bb_names(workspace)
    if any(name not in selected_bbs for name in needed):
        return False
    if mode == ADD and conflict == SKIP:
        return not conflicting_names(bb_data, needed)
    return True


def open_workspace(
    workspace: dict,
    filename: str,
    graph_checked: bool,
    selected_bbs: list[str],
    mol_checked: bool,
    mode: str,
    conflict: str,
    pathname: str,
    graph_data: dict,
    graphs: dict,
    bb_data: list[dict],
    color_data: dict,
) -> dict:
    """What opening the selected parts changes, by store (and "unassigned",
    the number of vertices left without their building block).

    The building blocks join the library, and every graph keeps only
    assignments to building blocks in it (renamed ones follow their new
    name). A graph of another topology type replaces that type's graph and
    opens it, like changing type (see type_switch.switch_type_graph).
    """
    page_type = topology_type_from_path(pathname)
    changes = {}
    renames = {}
    library = bb_data or []
    if selected_bbs:
        opened = [
            bb for bb in workspace[BUILDING_BLOCKS] if bb["name"] in selected_bbs
        ]
        library, colors, renames = merge_building_blocks(
            bb_data, color_data, opened, mode, conflict
        )
        changes["bbs"] = library
        changes["bb-colors"] = colors
    names = {bb["name"] for bb in library}

    # Graphs only follow renames of the building blocks they came with
    new_graph, unassigned = None, 0
    if graph_checked:
        new_graph, unassigned = reassign(
            file_graph(workspace, page_type), renames, names
        )
    if selected_bbs:
        current, current_unassigned = reassign(graph_data, {}, names)
        if not new_graph or new_graph["type"] != page_type:
            unassigned += current_unassigned
            changes["graph"] = current
        changes["graphs"] = {
            graph_type: reassign(stashed, {}, names)[0]
            for graph_type, stashed in graphs.items()
        }

    if new_graph:
        if new_graph["type"] == page_type:
            changes["graph"] = new_graph
        else:
            changes["graphs"] = {
                **changes.get("graphs", graphs),
                new_graph["type"]: new_graph,
            }
            changes["url"] = topology_type_path(new_graph["type"])
        changes["selection"] = True
        if mol_checked:
            changes["open-molecule"] = {"graph": new_graph, "mol": workspace[MOLECULE]}

    opened_parts = [
        part
        for part, opened in (
            (GRAPH, graph_checked),
            (BUILDING_BLOCKS, selected_bbs),
            (MOLECULE, mol_checked and new_graph),
        )
        if opened
    ]
    message = f"Opened {join_words([PARTS[part] for part in opened_parts])} from file {filename}"
    if unassigned:
        message += f"\n{vertices_text(unassigned)} lost their building block assignment(s)"
    changes["notification"] = notify(
        message, "warning" if unassigned else "success", duration=4000
    )
    changes["unassigned"] = unassigned
    return changes


def vertices_text(count: int) -> str:
    return f"{count} vertex" if count == 1 else f"{count} vertices"


# Outputs of the callbacks that open a workspace, by open_workspace's keys
OPEN_OUTPUTS = {
    "bbs": Output("bbs", "data", allow_duplicate=True),
    "bb-colors": Output("bb-colors", "data", allow_duplicate=True),
    "graph": Output("graph", "data", allow_duplicate=True),
    "graphs": Output("graphs", "data", allow_duplicate=True),
    "url": Output("url", "pathname", allow_duplicate=True),
    "selection": [
        Output("graph-selected-vertices", "data", allow_duplicate=True),
        Output("graph-selected-edges", "data", allow_duplicate=True),
        Output("bb-selected", "data", allow_duplicate=True),
    ],
    "open-molecule": Output("open-molecule", "data", allow_duplicate=True),
    "notification": Output("notifications", "sendNotifications", allow_duplicate=True),
}


def open_outputs(changes: dict) -> dict:
    """open_workspace's changes as the values of OPEN_OUTPUTS."""
    values = {key: changes.get(key, no_update) for key in OPEN_OUTPUTS}
    values["selection"] = (
        [None, None, None] if changes.get("selection") else [no_update] * 3
    )
    return values


@callback(
    output=dict(
        opened=OPEN_OUTPUTS,
        open_file=Output("open-file", "data"),
        cleared=Output({"type": "workspace-upload", "index": ALL}, "contents"),
    ),
    inputs=dict(
        all_contents=Input({"type": "workspace-upload", "index": ALL}, "contents"),
        all_filenames=State({"type": "workspace-upload", "index": ALL}, "filename"),
        pathname=State("url", "pathname"),
        graph_data=State("graph", "data"),
        graphs=State("graphs", "data"),
        bb_data=State("bbs", "data"),
        color_data=State("bb-colors", "data"),
    ),
    prevent_initial_call=True,
)
def read_file(
    all_contents, all_filenames, pathname, graph_data, graphs, bb_data, color_data
):
    """Shared by every ``workspace_upload`` upload. A file holding just a
    topology graph whose building blocks are all in the library opens
    straight away; any other goes to the open modal."""
    contents, filename = next(
        ((c, f) for c, f in zip(all_contents, all_filenames) if c),
        (None, None),
    )
    if not contents:
        raise PreventUpdate
    # Clear every upload so the same file can be opened again
    cleared = [None] * len(all_contents)
    no_change = open_outputs({})
    try:
        workspace = read_workspace(base64.b64decode(contents.split(",")[1]))
        if GRAPH in workspace:
            file_graph(workspace, topology_type_from_path(pathname))
    except Exception:
        return dict(
            opened={
                **no_change,
                "notification": notify(
                    f"Unable to open file {filename}", "danger", duration=4000
                ),
            },
            open_file=no_update,
            cleared=cleared,
        )

    names = {bb["name"] for bb in bb_data or []}
    if workspace_parts(workspace) == [GRAPH] and not any(
        vertex.get("building_block") not in names | {None}
        for vertex in workspace[GRAPH]["vertices"]
    ):
        changes = open_workspace(
            workspace, filename, True, [], False, ADD, REPLACE_EXISTING,
            pathname, graph_data, graphs, bb_data, color_data,
        )
        return dict(opened=open_outputs(changes), open_file=None, cleared=cleared)
    return dict(
        opened=no_change,
        open_file={"filename": filename, "workspace": workspace},
        cleared=cleared,
    )


@callback(
    Output("open-modal", "opened", allow_duplicate=True),
    Output("open-modal", "title"),
    Output("open-graph-checkbox", "checked", allow_duplicate=True),
    Output("open-graph-card", "style"),
    Output("open-bbs-section", "style"),
    Output("open-bb-checkboxes", "children"),
    Output("open-bbs", "value", allow_duplicate=True),
    Output("open-mol-checkbox", "checked", allow_duplicate=True),
    Output("open-mol-card", "style"),
    Output("open-bbs-mode-control", "value"),
    Output("open-conflict-control", "value"),
    Input("open-file", "data"),
    prevent_initial_call=True,
)
def show_open_modal(open_file):
    """Offer the file's parts, all selected."""
    if not open_file:
        raise PreventUpdate
    workspace = open_file["workspace"]
    names = opened_bb_names(workspace)
    has_graph = GRAPH in workspace
    has_mol = MOLECULE in workspace and has_graph
    return (
        True,
        f"Open {open_file['filename']}",
        has_graph,
        SHOWN if has_graph else HIDDEN,
        SHOWN if names else HIDDEN,
        [dmc.Checkbox(value=name, label=name) for name in names],
        names,
        has_mol,
        SHOWN if has_mol else HIDDEN,
        ADD,
        REPLACE_EXISTING,
    )


@callback(
    Output("open-bbs", "value", allow_duplicate=True),
    Output("open-bbs-checkbox", "checked"),
    Output("open-bbs-checkbox", "indeterminate"),
    Output("open-graph-checkbox", "checked", allow_duplicate=True),
    Output("open-mol-checkbox", "checked", allow_duplicate=True),
    Output("open-mol-checkbox", "disabled"),
    Input("open-bbs-checkbox", "checked"),
    Input("open-bbs", "value"),
    Input("open-graph-checkbox", "checked"),
    Input("open-mol-checkbox", "checked"),
    Input("open-bbs-mode-control", "value"),
    Input("open-conflict-control", "value"),
    State("open-file", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def sync_open_selection(
    all_checked, selected, graph_checked, mol_checked, mode, conflict, open_file, bb_data
):
    """Adjust the checkboxes so they only ever describe something that can
    be opened, as sync_save_selection in callbacks/shell/save.py does when
    saving. A molecule opens with its graph and building
    blocks, so checking it also checks those, unchecking any of them
    unchecks it, and it can't open when its building blocks would be
    skipped for ones in the library with the same names."""
    if not open_file:
        raise PreventUpdate
    workspace = open_file["workspace"]
    names = opened_bb_names(workspace)
    selected = list(selected or [])
    if ctx.triggered_id == "open-bbs-checkbox":
        selected = names if all_checked else []

    skipped = (
        MOLECULE in workspace
        and mode == ADD
        and conflict == SKIP
        and conflicting_names(bb_data, mol_bb_names(workspace))
    )
    if (
        ctx.triggered_id in ("open-bbs-mode-control", "open-conflict-control")
        and not skipped
        and MOLECULE in workspace
    ):
        # Skip unchecks the molecule, so leaving Skip checks it again
        mol_checked = True
    if ctx.triggered_id == "open-mol-checkbox" and mol_checked:
        graph_checked = True
        selected += [name for name in mol_bb_names(workspace) if name not in selected]
    if mol_checked and not can_open_mol(
        workspace, graph_checked, selected, mode, conflict, bb_data
    ):
        mol_checked = False

    selected = [name for name in names if name in selected]
    count = len(selected)
    every = bool(names) and count == len(names)
    return (
        selected,
        every,
        0 < count < len(names),
        graph_checked,
        mol_checked,
        bool(skipped),
    )


@callback(
    Output("open-bbs-mode-section", "style"),
    Output("open-conflict-section", "style"),
    Output("open-conflict-message", "children"),
    Output("open-assignment-alert", "children"),
    Output("open-button", "disabled"),
    Output("open-tooltip", "disabled"),
    Input("open-graph-checkbox", "checked"),
    Input("open-bbs", "value"),
    Input("open-mol-checkbox", "checked"),
    Input("open-bbs-mode-control", "value"),
    Input("open-conflict-control", "value"),
    State("open-file", "data"),
    State("url", "pathname"),
    State("graph", "data"),
    State("graphs", "data"),
    State("bbs", "data"),
    State("bb-colors", "data"),
    prevent_initial_call=True,
)
def show_open_choices(
    graph_checked,
    selected_bbs,
    mol_checked,
    mode,
    conflict,
    open_file,
    pathname,
    graph_data,
    graphs,
    bb_data,
    color_data,
):
    """Show how the building blocks join the library while some are
    selected, the ones named like building blocks in the library, and how
    many vertices will lose their building block."""
    if not open_file:
        raise PreventUpdate
    selected_bbs = selected_bbs or []
    conflicts = conflicting_names(bb_data, selected_bbs) if mode == ADD else []
    conflict_message = None
    if conflicts:
        conflict_message = (
            f"{join_words(conflicts)} {'is' if len(conflicts) == 1 else 'are'} "
            "already in your library"
        )

    assignment_alert = None
    if graph_checked or selected_bbs:
        changes = open_workspace(
            open_file["workspace"],
            open_file["filename"],
            bool(graph_checked),
            selected_bbs,
            False,
            mode,
            conflict,
            pathname,
            graph_data,
            graphs,
            bb_data,
            color_data,
        )
        unassigned = changes["unassigned"]
        if unassigned:
            assignment_alert = alert(
                f"{vertices_text(unassigned)} will lose their building block assignment(s)",
                "warning",
            )

    nothing = not (graph_checked or selected_bbs or mol_checked)
    return (
        SHOWN if selected_bbs else HIDDEN,
        SHOWN if conflicts else HIDDEN,
        conflict_message,
        assignment_alert,
        nothing,
        not nothing,
    )


@callback(
    output=dict(
        opened=OPEN_OUTPUTS,
        modal_opened=Output("open-modal", "opened", allow_duplicate=True),
        open_file=Output("open-file", "data", allow_duplicate=True),
    ),
    inputs=dict(
        n_clicks=Input("open-button", "n_clicks"),
        graph_checked=State("open-graph-checkbox", "checked"),
        selected_bbs=State("open-bbs", "value"),
        mol_checked=State("open-mol-checkbox", "checked"),
        mode=State("open-bbs-mode-control", "value"),
        conflict=State("open-conflict-control", "value"),
        open_file=State("open-file", "data"),
        pathname=State("url", "pathname"),
        graph_data=State("graph", "data"),
        graphs=State("graphs", "data"),
        bb_data=State("bbs", "data"),
        color_data=State("bb-colors", "data"),
    ),
    prevent_initial_call=True,
)
def open_selected(
    n_clicks,
    graph_checked,
    selected_bbs,
    mol_checked,
    mode,
    conflict,
    open_file,
    pathname,
    graph_data,
    graphs,
    bb_data,
    color_data,
):
    if not n_clicks or not open_file:
        raise PreventUpdate
    workspace = open_file["workspace"]
    graph_checked = bool(graph_checked) and GRAPH in workspace
    selected_bbs = [
        name for name in selected_bbs or [] if name in opened_bb_names(workspace)
    ]
    mol_checked = bool(mol_checked) and can_open_mol(
        workspace, graph_checked, selected_bbs, mode, conflict, bb_data
    )
    if not (graph_checked or selected_bbs):
        raise PreventUpdate
    changes = open_workspace(
        workspace,
        open_file["filename"],
        graph_checked,
        selected_bbs,
        mol_checked,
        mode,
        conflict,
        pathname,
        graph_data,
        graphs,
        bb_data,
        color_data,
    )
    return dict(opened=open_outputs(changes), modal_opened=False, open_file=None)
