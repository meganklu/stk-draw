from dash import dcc, html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from components.stk_molecule.menu import MOL_EXPORT_FORMATS
from components.topology_graph.menu import open_graph_file_item
from components.topology_graph.modals import vertex_colors_modal

# Kept outside the menus, which can unmount their contents when closed
file_downloads = html.Div(
    [
        dcc.Download(id="download-mol"),
        dcc.Download(id="download-graphics"),
        dcc.Download(id="download-file"),
    ]
)


export_dropdown = dmc.SubMenu(
    [
        dmc.SubMenuTarget(
            dmc.SubMenuItem(
                "Export",
                rightSection=DashIconify(icon="radix-icons:chevron-right"),
            )
        ),
        dmc.SubMenuDropdown(
            [
                dmc.MenuLabel("Molecule"),
                *(
                    dmc.MenuItem(
                        label,
                        id={"type": "export-mol-button", "index": extension},
                        n_clicks=0,
                    )
                    for extension, label in MOL_EXPORT_FORMATS.items()
                ),
                dmc.MenuDivider(),
                dmc.MenuLabel("Graphics"),
                dmc.MenuItem("Topology graph (.png)", id="graph-to-png-button", n_clicks=0),
                dmc.MenuItem("Molecule (.png)", id="mol-to-png-button", n_clicks=0),
            ],
        ),
    ],
    id="export-dropdown",
)

file_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "File",
                variant="subtle",
                rightSection=DashIconify(icon="radix-icons:chevron-down"),
            )
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("New topology graph", id="new-button", n_clicks=0),
                dmc.MenuDivider(),
                open_graph_file_item("file-dropdown"),
                dmc.MenuDivider(),
                dmc.MenuItem("Save topology graph to file", id="save-button", n_clicks=0),
                dmc.MenuDivider(),
                export_dropdown,
            ],
        ),
    ],
    id="file-dropdown",
    # dcc.Upload must stay mounted while its file dialog is open
    keepMounted=True,
    position="bottom-start",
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


menu_bar = html.Div(
    [
        dmc.Group(
            [
                dmc.Group([file_dropdown, view_dropdown], gap=0),
            ],
            gap="sm",
            mb="xs",
        ),
        file_downloads,
        vertex_colors_modal,
    ]
)
