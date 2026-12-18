"""
Topology Graph File Callbacks
=============================


Callbacks for creating, opening and saving topology graphs.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    no_update,
    ALL,
)
from dash.exceptions import PreventUpdate
from topology_graph.topology_graph import TopologyGraph
from topology_types.registry import (
    TOPOLOGY_TYPES,
    topology_type_from_path,
    topology_type_path,
)
from components.common.notification import notify
import json
import base64


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("graph-new-button", "n_clicks"),
    State("url", "pathname"),
    prevent_initial_call=True,
)
def new_graph(n_clicks, pathname):
    """New empty graph of the open topology type."""
    page_type = topology_type_from_path(pathname)
    if page_type is None:
        raise PreventUpdate
    graph = TopologyGraph(page_type)
    label = TOPOLOGY_TYPES[page_type].label.lower()
    return (
        graph.to_dict(),
        None,
        None,
        notify(f"New {label} topology graph created", "success", duration=3000),
    )


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graphs", "data", allow_duplicate=True),
    Output("url", "pathname", allow_duplicate=True),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output({"type": "graph-upload", "index": ALL}, "contents"),
    Input({"type": "graph-upload", "index": ALL}, "contents"),
    State({"type": "graph-upload", "index": ALL}, "filename"),
    State("url", "pathname"),
    State("graphs", "data"),
    prevent_initial_call=True,
)
def open_from_file(all_contents, all_filenames, pathname, graphs):
    """Shared by every ``graph_upload`` upload.

    A graph of another topology type replaces that type's graph and opens
    it, keeping the open type's graph. A graph without a type (saved before
    graphs had types) opens as the open type.
    """
    contents, filename = next(
        ((c, f) for c, f in zip(all_contents, all_filenames) if c),
        (None, None),
    )
    if not contents:
        raise PreventUpdate
    # Clear every upload so the same file can be opened again
    cleared = [None] * len(all_contents)
    page_type = topology_type_from_path(pathname)
    content_type, content_string = contents.split(",")
    graph_data_string = base64.b64decode(content_string)
    try:
        graph_data = json.loads(graph_data_string)
        graph_data["type"] = graph_data.get("type") or page_type
        if graph_data["type"] not in TOPOLOGY_TYPES:
            raise ValueError(f"Unknown topology type {graph_data['type']}")
        graph = TopologyGraph.from_dict(graph_data)
    except Exception:
        return (
            no_update,
            no_update,
            no_update,
            no_update,
            no_update,
            notify(f"Unable to open file {filename}", "danger", duration=4000),
            cleared,
        )
    message = notify(f"Opened topology graph from file {filename}", "success", duration=3000)
    if graph.type == page_type:
        return graph.to_dict(), no_update, no_update, None, None, message, cleared
    # Shown once its type opens (see type_switch.switch_type_graph)
    return (
        no_update,
        {**graphs, graph.type: graph.to_dict()},
        topology_type_path(graph.type),
        no_update,
        no_update,
        message,
        cleared,
    )


@callback(
    Output("graph-file-download", "data"),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("graph-save-button", "n_clicks"),
    Input("rail-save-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def save_to_file(menu_clicks, rail_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return (
        dict(
            content=json.dumps(graph_data, indent=4),
            filename=f"{graph.name}_graph.json",
        ),
        notify(
            f"Saved topology graph to file {graph.name}_graph.json", "success", duration=3000
        ),
    )


@callback(
    Output("graph-save-button", "disabled"),
    Output("rail-save-button", "disabled"),
    Output("graph-export-png-button", "disabled"),
    Input("graph", "data"),
)
def enable_export_graph(graph_data):
    if graph_data["type"] and graph_data["vertices"]:
        return False, False, False
    return True, True, True
