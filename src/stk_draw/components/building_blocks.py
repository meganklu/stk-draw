import dash_bootstrap_components as dbc

from views.building_blocks import building_block_view


building_blocks_modal = dbc.Modal(
    [
        dbc.ModalHeader(dbc.ModalTitle("Building blocks")),
        # Updated with the current building blocks each time it opens
        dbc.ModalBody(
            id="building-blocks-modal-body",
            children=[
                dbc.Row(
                    children=[
                        dbc.Col(
                            dbc.Select(
                                id="bb-select",
                                options=[],
                            ),
                            width="auto",
                            style={"flex": "5 0 60vw"},
                        ),
                        dbc.Col(
                            dbc.Button(
                                "Add new building block",
                                id="add-bb-button",
                                n_clicks=0,
                            ),
                            width="auto",
                        ),
                    ],
                    align="end",
                    justify="start",
                    class_name="menu-row mb-2 gy-2",
                ),
                dbc.Row(
                    style={"height": "60vh"},
                    justify="center",
                    children=dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    building_block_view
                                ],
                                style={"minHeight": 0},
                            ),
                            id="building-block-card",
                            outline=True,
                            class_name="h-100",
                        ),
                    ),
                )
            ]
        ),
        dbc.ModalFooter(
            [
                dbc.Button(
                    "Reset",
                    id="reset-building-blocks-button",
                    outline=True,
                    n_clicks=0,
                ),
                dbc.Button(
                    "Save",
                    id="save-building-blocks-button",
                    class_name="ms-auto",
                    n_clicks=0,
                ),
            ]
        ),
    ],
    id="building-blocks-modal",
    size="xl",
    is_open=False,
)
