"""
stk Graph Callbacks
===================


Callbacks for opening topology graphs from stk.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
)
from topology_graph.topology_graph import TopologyGraph
from stk_utils.topology_graphs import TOPOLOGY_GRAPHS, topology_graph_options
from components.common.notification import notify


@callback(
    Output("stk-graph-modal", "opened", allow_duplicate=True),
    Input("open-from-stk-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_stk_graph_modal(n_clicks):
    return True


@callback(
    Output("stk-graph-select", "data"),
    Output("stk-graph-select", "value", allow_duplicate=True),
    Input("type-select", "value"),
    prevent_initial_call=True,
)
def set_stk_graph_select(type):
    return topology_graph_options(type), None


@callback(
    Output("stk-graph-code-highlight", "code"),
    Output("stk-graph-code-highlight", "styles"),
    Input("stk-graph-select", "value"),
    State("type-select", "value"),
)
def show_stk_graph_docs(stk_graph, type):
    if stk_graph:
        module = TOPOLOGY_GRAPHS[type][stk_graph]
        return module.__doc__, {}
    return "", {"display": "none"}


@callback(
    Output("open-stk-button", "disabled"),
    Input("stk-graph-select", "value"),
)
def enable_open_stk_button(stk_graph):
    return not stk_graph


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("stk-graph-modal", "opened", allow_duplicate=True),
    Output("stk-graph-select", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("open-stk-button", "n_clicks"),
    State("stk-graph-select", "value"),
    State("type-select", "value"),
    prevent_initial_call=True,
)
def open_stk_graph(n_clicks, stk_graph, type):
    module = TOPOLOGY_GRAPHS[type][stk_graph]
    graph = TopologyGraph.from_stk_code(stk_graph, type, module)
    return (
        graph.to_dict(),
        False,
        None,
        notify(f"Opened stk topology graph {stk_graph}", "success"),
    )
