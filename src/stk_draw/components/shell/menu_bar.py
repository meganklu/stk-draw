from dash import dcc, html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from components.stk_molecule.menu import MOL_EXPORT_FORMATS
from components.topology_graph.menu import graph_upload_item

# Kept outside the menus, which can unmount their contents when closed
file_downloads = html.Div(
    [
        dcc.Download(id="mol-file-download"),
        dcc.Download(id="graphics-download"),
        dcc.Download(id="graph-file-download"),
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
                        id={"type": "mol-export-button", "index": extension},
                        n_clicks=0,
                    )
                    for extension, label in MOL_EXPORT_FORMATS.items()
                ),
                dmc.MenuDivider(),
                dmc.MenuLabel("Graphics"),
                dmc.MenuItem("Topology graph (.png)", id="graph-export-png-button", n_clicks=0),
                dmc.MenuItem("Molecule (.png)", id="mol-export-png-button", n_clicks=0),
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
                dmc.MenuItem("New topology graph", id="file-new-graph-button", n_clicks=0),
                dmc.MenuDivider(),
                graph_upload_item("file-dropdown"),
                dmc.MenuDivider(),
                dmc.MenuItem("Save topology graph to file", id="graph-save-button", n_clicks=0),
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


menu_bar = html.Div(
    [
        dmc.Group(
            [
                dmc.Group([file_dropdown], gap=0),
            ],
            gap="sm",
            mb="xs",
        ),
        file_downloads,
    ]
)
