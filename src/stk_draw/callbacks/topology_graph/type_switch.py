"""
Topology Type Switch Callbacks
==============================


Callbacks that keep one topology graph per topology type.
"""

from dash import callback, Input, Output, State
from dash.exceptions import PreventUpdate

from topology_graph.topology_graph import TopologyGraph
from topology_types.registry import topology_type_from_path


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graphs", "data"),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Input("url", "pathname"),
    State("graph", "data"),
    State("graphs", "data"),
    # Also on load, for a type opened directly by its URL
    prevent_initial_call="initial_duplicate",
)
def switch_type_graph(pathname, graph_data, graphs):
    """Put away the previous type's graph and show the open type's graph
    (a new one the first time the type is opened)."""
    page_type = topology_type_from_path(pathname)
    if page_type is None or graph_data["type"] == page_type:
        raise PreventUpdate
    graphs = {**graphs, graph_data["type"]: graph_data}
    page_graph = graphs.pop(page_type, None)
    if page_graph is None:
        page_graph = TopologyGraph(page_type).to_dict()
    return page_graph, graphs, None, None
