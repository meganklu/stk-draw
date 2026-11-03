from dash import html
import dash_bootstrap_components as dbc
from dash_extensions import EventListener


name_row = dbc.Row(
    children=[
        dbc.Col(
            dbc.Row(
                [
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
                        width=9,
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
                        ],
                        width=3,
                    ),
                ],
                align="center",
                justify="start",
            ),
        ),
        dbc.Col(
            children=[
                html.Span(
                    [
                        dbc.Label(className="fa fa-moon", html_for="color-mode-switch"),
                        dbc.Switch( id="color-mode-switch", value=True, class_name="d-inline-block ms-1", persistence=True),
                        dbc.Label(className="fa fa-sun", html_for="color-mode-switch"),
                    ]
                )
            ],
            width="auto",
        )
    ],
    align="center",
    justify="between",
    class_name="mb-2",
)
