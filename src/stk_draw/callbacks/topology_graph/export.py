"""
Topology Graph Export Callbacks
===============================


Callbacks for exporting the topology graph as stk code (its image is
exported from the rail, see callbacks/shell/export_images.py).
"""

from dash import (
    callback,
    Input,
    Output,
    State,
)
from topology_graph.topology_graph import TopologyGraph
from components.common.notification import notify


@callback(
    Output("graph-stk-code-modal", "opened"),
    Input("rail-stk-code-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_stk_code_modal(n_clicks):
    return True


@callback(
    Output("graph-stk-code-highlight", "code"),
    Input("graph", "data"),
)
def generate_stk_code(graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return graph.to_code_block()


@callback(
    Output("graph-stk-code-download", "data"),
    Input("graph-export-stk-code-button", "n_clicks"),
    State("graph-stk-code-highlight", "code"),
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
    Input("graph-stk-code-download", "data"),
    prevent_initial_call=True,
)
def export_stk_code_message(export_data):
    return notify(
        f"Exported topology graph stk code to file {export_data['filename']}",
        "success",
        duration=3000,
    )

