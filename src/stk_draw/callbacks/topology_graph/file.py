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
from components.common.notification import notify
import json
import base64


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("file-new-graph-button", "n_clicks"),
    Input("graph-new-button", "n_clicks"),
    prevent_initial_call=True,
)
def new_graph(file_n_clicks, open_n_clicks):
    graph = TopologyGraph("")
    return (
        graph.to_dict(),
        None,
        None,
        notify("New topology graph created", "success"),
    )


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output({"type": "graph-upload", "index": ALL}, "contents"),
    Input({"type": "graph-upload", "index": ALL}, "contents"),
    State({"type": "graph-upload", "index": ALL}, "filename"),
    prevent_initial_call=True,
)
def open_from_file(all_contents, all_filenames):
    """Shared by every ``graph_upload_item`` upload."""
    contents, filename = next(
        ((c, f) for c, f in zip(all_contents, all_filenames) if c),
        (None, None),
    )
    if not contents:
        raise PreventUpdate
    # Clear every upload so the same file can be opened again
    cleared = [None] * len(all_contents)
    content_type, content_string = contents.split(",")
    graph_data_string = base64.b64decode(content_string)
    try:
        graph_data = json.loads(graph_data_string)
        graph = TopologyGraph.from_dict(graph_data)
        return (
            graph.to_dict(),
            None,
            None,
            notify(f"Opened topology graph from file {filename}", "success"),
            cleared,
        )
    except Exception:
        return (
            no_update,
            no_update,
            no_update,
            notify(f"Unable to open file {filename}", "danger"),
            cleared,
        )


@callback(
    Output("graph-file-download", "data"),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("graph-save-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def save_to_file(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return (
        dict(
            content=json.dumps(graph_data, indent=4),
            filename=f"{graph.name}_graph.json",
        ),
        notify(
            f"Saved topology graph to file {graph.name}_graph.json", "success"
        ),
    )


@callback(
    Output("graph-save-button", "disabled"),
    Output("graph-export-png-button", "disabled"),
    Input("graph", "data"),
)
def enable_export_graph(graph_data):
    if graph_data["type"] and graph_data["vertices"]:
        return False, False
    return True, True
