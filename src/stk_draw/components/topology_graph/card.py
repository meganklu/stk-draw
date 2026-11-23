from dash import html
import dash_mantine_components as dmc

from components.topology_graph.menu import graph_menu, graph_upload
from components.topology_graph.view import graph_view


graph_card = dmc.Card(
    [
        dmc.LoadingOverlay(
            visible=True,
            id="graph-loading-overlay",
            overlayProps={"blur": 2},
            zIndex=10,
        ),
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
                # Drop a .json file on the graph to open it (overlay not
                # wrapped around the view to prevent rendering issues)
                graph_upload(
                    "graph-drop",
                    None,
                    disable_click=True,
                    className="graph-drop-zone",
                    # Added to className while a file is dragged over it
                    className_active="graph-drop-active",
                ),
            ],
            className="graph-drop-section",
            p="md",
            style={"flex": 1, "minHeight": 0},
        ),
    ],
    id="graph-card",
    withBorder=True,
    padding=0,
)
