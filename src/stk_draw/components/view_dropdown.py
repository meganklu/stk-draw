from dash import html
import dash_mantine_components as dmc
from dash_iconify import DashIconify


def vertex_color_selector(graph):
    children = []
    for vertex_type, (r, g, b) in graph.vertex_type_colors.items():
        children.append(
            dmc.ColorInput(
                id=f"{vertex_type}-color",
                label=vertex_type,
                value=f"rgb({r}, {g}, {b})",
                format="rgb",
            )
        )
    return dmc.SimpleGrid(children, cols={"base": 1, "sm": 2})


vertex_colors_modal = dmc.Modal(
    [
        # Filled with the current graph's colors each time it opens
        html.Div(id="vertex-colors-selector", children=[]),
        dmc.Group(
            [
                dmc.Button(
                    "Reset",
                    id="reset-vertex-colors-button",
                    variant="outline",
                    n_clicks=0,
                ),
                dmc.Button(
                    "Save",
                    id="save-vertex-colors-button",
                    n_clicks=0,
                ),
            ],
            className="modal-footer",
            justify="space-between",
        ),
    ],
    id="vertex-colors-modal",
    title="Vertex type colors",
    size=500,
    opened=False,
)

appearance_dropdown = dmc.SubMenu(
    [
        dmc.SubMenuTarget(
            dmc.SubMenuItem(
                "Appearance",
                rightSection=DashIconify(icon="radix-icons:chevron-right"),
            )
        ),
        dmc.SubMenuDropdown(
            [
                dmc.MenuItem("Increase tube radius", id="increase-tube-radius-button", n_clicks=0, closeMenuOnClick=False),
                dmc.MenuItem("Decrease tube radius", id="decrease-tube-radius-button", n_clicks=0, disabled=False, closeMenuOnClick=False),
                dmc.MenuItem("Reset tube radius", id="reset-tube-radius-button", n_clicks=0),
                dmc.MenuDivider(),
                dmc.MenuItem("Increase sphere radius", id="increase-sphere-radius-button", n_clicks=0, closeMenuOnClick=False),
                dmc.MenuItem("Decrease sphere radius", id="decrease-sphere-radius-button", n_clicks=0, disabled=False, closeMenuOnClick=False),
                dmc.MenuItem("Reset sphere radius", id="reset-sphere-radius-button", n_clicks=0),
                dmc.MenuDivider(),
                dmc.MenuItem("Edit vertex type colors", id="vertex-colors-modal-button", n_clicks=0),
            ],
        ),
    ],
    id="appearance-dropdown",
)

view_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "View",
                variant="subtle",
                rightSection=DashIconify(icon="radix-icons:chevron-down"),
            )
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Reset window layout", id="reset-window-layout-button", n_clicks=0),
                dmc.MenuDivider(),
                dmc.MenuItem("Reset topology graph camera", id="reset-graph-camera-button", n_clicks=0),
                dmc.MenuItem("Reset stk molecule camera", id="reset-mol-camera-button", n_clicks=0),
                dmc.MenuItem("Reset cameras", id="reset-cameras-button", n_clicks=0),
                dmc.MenuDivider(),
                appearance_dropdown,
            ],
        ),
    ],
    id="view-dropdown",
    position="bottom-start",
    keepMounted=True,
)
