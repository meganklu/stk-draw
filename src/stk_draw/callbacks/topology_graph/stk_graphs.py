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
    Output("graph-stk-graph-modal", "opened", allow_duplicate=True),
    Input("graph-stk-graph-modal-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_stk_graph_modal(n_clicks):
    return True


@callback(
    Output("graph-stk-graph-select", "data"),
    Output("graph-stk-graph-select", "value", allow_duplicate=True),
    Input("graph-type-select", "value"),
    prevent_initial_call=True,
)
def set_stk_graph_select(type):
    return topology_graph_options(type), None


@callback(
    Output("graph-stk-graph-code-highlight", "code"),
    Output("graph-stk-graph-code-highlight", "styles"),
    Input("graph-stk-graph-select", "value"),
    State("graph-type-select", "value"),
)
def show_stk_graph_docs(stk_graph, type):
    if stk_graph:
        module = TOPOLOGY_GRAPHS[type][stk_graph]
        return module.__doc__, {}
    return "", {"display": "none"}


@callback(
    Output("graph-open-stk-graph-button", "disabled"),
    Input("graph-stk-graph-select", "value"),
)
def enable_open_stk_button(stk_graph):
    return not stk_graph


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graph-stk-graph-modal", "opened", allow_duplicate=True),
    Output("graph-stk-graph-select", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("graph-open-stk-graph-button", "n_clicks"),
    State("graph-stk-graph-select", "value"),
    State("graph-type-select", "value"),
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
