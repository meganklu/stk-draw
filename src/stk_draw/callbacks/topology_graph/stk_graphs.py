"""
stk Graph Callbacks
===================


Callbacks for opening topology graphs from stk.
"""

from dash import (
    callback,
    html,
    Input,
    Output,
    State,
)
from dash.exceptions import PreventUpdate
from markdown2dash import create_parser
from topology_graph.topology_graph import TopologyGraph
from topology_types.registry import TOPOLOGY_TYPES
from components.common.notification import notify
from utils.rst_docs import rst_to_markdown


parse_markdown = create_parser([])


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
    Input("graph-stk-graph-modal", "opened"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def set_stk_graph_select(opened, graph_data):
    """Offer the stk graphs of the current graph's topology type."""
    if not opened:
        raise PreventUpdate
    topology_type = TOPOLOGY_TYPES.get(graph_data["type"])
    return topology_type.stk_graph_options if topology_type else [], None


@callback(
    Output("graph-stk-graph-docs", "children"),
    Output("graph-stk-graph-docs-scroll", "h"),
    Input("graph-stk-graph-select", "value"),
    State("graph", "data"),
)
def show_stk_graph_docs(stk_graph, graph_data):
    """Show the selected stk graph's docstring, hidden when none is selected."""
    if stk_graph:
        module = TOPOLOGY_TYPES[graph_data["type"]].get_stk_graph(stk_graph)
        return parse_markdown(rst_to_markdown(module.__doc__)), 500
    return [], 0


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
    State("graph", "data"),
    prevent_initial_call=True,
)
def open_stk_graph(n_clicks, stk_graph, graph_data):
    type = graph_data["type"]
    module = TOPOLOGY_TYPES[type].get_stk_graph(stk_graph)
    graph = TopologyGraph.from_stk_code(stk_graph, type, module)
    return (
        graph.to_dict(),
        False,
        None,
        notify(
            html.Span(["Opened ", html.I("stk"), f" topology graph {stk_graph}"]),
            "success",
            duration=3000,
        ),
    )
