from dash import html, dcc
import dash_bootstrap_components as dbc

export_dropdown = dbc.DropdownMenu(
    [
        dbc.DropdownMenuItem("Molecule", header=True),
        dcc.Download(id="download-mol"),
        dbc.DropdownMenuItem("MDL V3000 MOL file (.mol)", id="to-mol-button"),
        dbc.DropdownMenuItem("XYZ file (.xyz)", id="to-xyz-button"),
        dbc.DropdownMenuItem("PDB file (.pdb)", id="to-pdb-button"),
        dbc.DropdownMenuItem(divider=True),
        dbc.DropdownMenuItem("Graphics", header=True),
        dcc.Download(id="download-graphics"),
        dbc.DropdownMenuItem(
            "Topology graph (.png)", id="graph-to-png-button"
        ),
        dbc.DropdownMenuItem("Molecule (.png)", id="mol-to-png-button"),
    ],
    id="export-dropdown",
    direction="end",
    label="Export",
    class_name="internal-dropdown",
)

file_dropdown = dbc.DropdownMenu(
    [
        dbc.DropdownMenuItem("New", id="new-button"),
        dbc.DropdownMenuItem(divider=True),
        dcc.Upload(
            id="upload-file",
            children=dbc.DropdownMenuItem(
                "Open topology graph from file", id="open-button"
            ),
            accept=".json",
        ),
        dbc.DropdownMenuItem(divider=True),
        html.Div(
            [
                dbc.DropdownMenuItem(
                    "Save topology graph to file",
                    id="save-button",
                ),
                dcc.Download(id="download-file"),
            ]
        ),
        dbc.DropdownMenuItem(divider=True),
        export_dropdown,
    ],
    id="file-dropdown",
    label="File",
    nav=True,
)
