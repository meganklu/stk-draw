from dash import html
import dash_mantine_components as dmc

from components.common.tooltip import with_tooltip
from topology_types.registry import topology_type_options


graph_type_select = dmc.Select(
    id="graph-type-select",
    **{"aria-label": "Topology graph type"},
    className="menu-select",
    data=topology_type_options(),
    placeholder="Select topology graph type",
    allowDeselect=False,
    searchable=True,
)


graph_type_menu = html.Div(
    [
        dmc.Group(
            children=[
                dmc.Title("Topology graph type", order=3, className="menu-label"),
            ],
            gap="sm",
            justify="flex-start",
            mb="xs",
            className="menu-row",
        ),
        dmc.Group(
            children=[
                graph_type_select,
            ],
            gap="sm",
            justify="center",
            mb="xs",
            className="menu-row",
        ),
        dmc.Group(
            children=[
                # Change the open graph's type to the selected type
                with_tooltip(
                    dmc.Button(
                        "Convert existing graph to type",
                        id="graph-change-type-button",
                        n_clicks=0,
                        disabled=True,
                        variant="outline",
                    ),
                    id="graph-change-type-tooltip",
                    label="Select different topology graph type to convert to",
                ),
                # Open the selected type's graph (a new one the first time)
                with_tooltip(
                    dmc.Button(
                        "Open graph type",
                        id="graph-open-type-button",
                        n_clicks=0,
                        disabled=True,
                    ),
                    id="graph-open-type-tooltip",
                    label="Select different topology graph type to open",
                ),
            ],
            gap="sm",
            justify="center",
            className="menu-row",
        ),
    ]
)


graph_type_card = dmc.Card(
    [
        dmc.CardSection(
            children=[
                graph_type_menu,
            ],
            p="md",
        ),
    ],
    id="graph-type-card",
    withBorder=True,
    padding=0,
)


workspace_layout_menu = html.Div(
    [
        dmc.Group(
            children=[
                dmc.Title("Workspace layout", order=3, className="menu-label"),
                dmc.Button(
                    "Reset workspace layout",
                    id="reset-workspace-layout-button",
                    n_clicks=0,
                ),
            ],
            gap="sm",
            justify="center",
            className="menu-row",
        ),
    ]
)


# Only shown while the workspace has splitters
workspace_layout_card = dmc.Card(
    [
        dmc.CardSection(
            children=[
                workspace_layout_menu,
            ],
            p="md",
        ),
    ],
    id="workspace-layout-card",
    withBorder=True,
    padding=0,
    style={"display": "none"},
    **{"data-status": "primary"},
)


nav_drawer = dmc.Drawer(
    title=dmc.Group(
        [
            # Names the drawer
            dmc.Image(
                src="/assets/stk-draw.svg",
                h="3.5rem",
                alt="stk-draw",
            ),
        ],
        gap="xs",
    ),
    id="nav-drawer",
    opened=False,
    closeButtonProps={"aria-label": "Close navigation"},
    keepMounted=False, # Prevent dropped callback updates while hidden (e.g., changing card color)
    children=dmc.Stack(
        [
            graph_type_card,
            workspace_layout_card,
        ],
        gap="md",
    ),
)
