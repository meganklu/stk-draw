from dash import dcc, html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

# Kept outside the menus, which can unmount their contents when closed
file_downloads = html.Div(
    [
        dcc.Download(id="download-mol"),
        dcc.Download(id="download-graphics"),
        dcc.Download(id="download-file"),
    ]
)

def open_graph_file_item(index, label="Open topology graph from file"):
    """Menu item that opens a topology graph from a .json file.

    All instances share one callback via the pattern-matching id
    ``{"type": "upload-graph-file", "index": index}``, so ``index`` must be
    unique per instance. The containing ``dmc.Menu`` needs
    ``keepMounted=True`` so the upload stays mounted while its file dialog
    is open.
    """
    return dcc.Upload(
        id={"type": "upload-graph-file", "index": index},
        children=dmc.MenuItem(label, n_clicks=0),
        accept=".json",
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
                dmc.MenuItem("MDL V3000 MOL file (.mol)", id="to-mol-button", n_clicks=0),
                dmc.MenuItem("XYZ file (.xyz)", id="to-xyz-button", n_clicks=0),
                dmc.MenuItem("PDB file (.pdb)", id="to-pdb-button", n_clicks=0),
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
                dmc.MenuItem("New", id="new-button", n_clicks=0),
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
