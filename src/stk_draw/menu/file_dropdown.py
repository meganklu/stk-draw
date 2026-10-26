from dash import html, dcc
import dash_bootstrap_components as dbc

file_dropdown = dbc.DropdownMenu(
    [
        dcc.Upload(
            id="upload-file",
            children=dbc.DropdownMenuItem("Open from file", id="open-button"),
            accept=".json",
        ),
        html.Div(
            [
                dbc.DropdownMenuItem(
                    "Save to file",
                    id="save-button",
                ),
                dcc.Download(id="download-file"),
            ]
        ),
    ],
    id="file-dropdown",
    label="File",
)
