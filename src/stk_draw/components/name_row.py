import dash_bootstrap_components as dbc
from dash_extensions import EventListener


def name_row(initial_graph):
    return dbc.Row(
        children=[
            dbc.Col(
                EventListener(
                    id="name-input-listener",
                    events=[{"event": "dblclick", "props": ["target.value", "target.id"]}],
                    children=dbc.Input(
                        id="name-input",
                        placeholder="topology_graph",
                        value=initial_graph.name,
                        type="text",
                        size="lg",
                        readonly=True,
                        n_submit=0,
                    ),
                ),
            ),
            dbc.Col(dbc.Button("Edit name", id="name-button", type="submit")),
        ],
        align="center",
        justify="start",
        class_name="mb-2",
    )
