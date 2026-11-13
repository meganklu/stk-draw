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


# Molecule export formats: file extension -> menu label.
# The extension is the button's pattern-matching index; the callback in
# callbacks/stk_molecule.py maps it to an stk writer.
MOL_EXPORT_FORMATS = {
    "mol": "MDL V3000 MOL file (.mol)",
    "xyz": "XYZ file (.xyz)",
    "pdb": "PDB file (.pdb)",
}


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
