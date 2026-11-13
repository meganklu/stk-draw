from dash import html
import dash_mantine_components as dmc

from components.topology_graph.menu import graph_menu
from components.topology_graph.view import graph_view


graph_card = dmc.Card(
    [
        html.Div(graph_menu, className="menu-card-header"),
        dmc.CardSection(
            children=[
                dmc.LoadingOverlay(
                    visible=True,
                    id="graph-loading-overlay",
                    overlayProps={"blur": 2},
                    zIndex=10,
                ),
                dmc.FloatingTooltip(
                    label="",
                    id="graph-view-tooltip",
                    disabled=True,
                    multiline=True,
                    offset=15,
                    boxWrapperProps={"w": "100%", "h": "100%"},
                    children=graph_view,
                ),
            ],
            p="md",
            style={"flex": 1, "minHeight": 0},
        ),
    ],
    id="graph-card",
    withBorder=True,
    padding=0,
)
