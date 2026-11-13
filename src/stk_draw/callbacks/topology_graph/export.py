"""
Topology Graph Export Callbacks
===============================


Callbacks for exporting the topology graph as stk code and
graphics.
"""

from dash import (
    callback,
    clientside_callback,
    Input,
    Output,
    State,
    ClientsideFunction,
)
from topology_graph.topology_graph import TopologyGraph
from components.common.notification import notify


clientside_callback(
    ClientsideFunction(namespace="export", function_name="export_graphics"),
    Input("graph-to-png-button", "n_clicks"),
    State("topology-graph-view", "id"),
    State("graph", "data"),
    prevent_initial_call=True,
)


@callback(
    Output("stk-code-modal", "opened"),
    Input("stk-code-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_stk_code_modal(n_clicks):
    return True


@callback(
    Output("stk-code-highlight", "code"),
    Input("graph", "data"),
)
def generate_stk_code(graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return graph.to_code_block()


@callback(
    Output("download-stk-code", "data"),
    Input("export-stk-code-button", "n_clicks"),
    State("stk-code-highlight", "code"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def export_stk_code(n_clicks, stk_code, graph_data):
    return dict(
        content=stk_code,
        filename=f"{graph_data['name']}_code.py",
    )


@callback(
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("download-stk-code", "data"),
    prevent_initial_call=True,
)
def export_stk_code_message(export_data):
    return notify(
        f"Exported topology graph stk code to file {export_data['filename']}",
        "success",
    )
