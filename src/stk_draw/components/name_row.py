import dash_bootstrap_components as dbc
from dash_extensions import EventListener


name_row = dbc.Row(
    children=[
        dbc.Col(
            EventListener(
                id="name-input-listener",
                events=[{"event": "dblclick", "props": ["target.value", "target.id"]}],
                children=dbc.Input(
                    id="name-input",
                    placeholder="topology_graph",
                    value="",
                    type="text",
                    size="lg",
                    readonly=True,
                    n_submit=0,
                    n_blur=0,
                ),
            ),
        ),
        dbc.Col(
            children=[
                dbc.Button("Edit name", id="name-button", type="submit"),
                dbc.Button(
                    "Save name",
                    id="name-save-button",
                    type="submit",
                    style={"display": "none"},
                ),
            ]
        ),
    ],
    align="center",
    justify="start",
    class_name="mb-2",
)
