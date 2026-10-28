from dash import html
import dash_bootstrap_components as dbc

from views.building_blocks import building_block_view

building_block_modal = dbc.Modal(
    [
        dbc.ModalHeader(dbc.ModalTitle("Building blocks")),
        # Updated with the current building blocks each time it opens
        dbc.ModalBody(
            id="building-blocks-modal-body",
            children=[
                dbc.Select(
                    id="bb-select",
                    options=[{"label": "Add building block", "value": "", "disabled": True}],
                ),
                html.Div(
                    style={"width": "100%", "height": "60vh"},
                    children=building_block_view,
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

building_block_dropdown = dbc.DropdownMenu(
    [
        dbc.DropdownMenuItem("Open building blocks window", id="open-bb-window-button"),
        dbc.DropdownMenuItem("Add building block", id="add-bb-button"),
        building_block_modal,
    ],
    id="building-block-dropdown",
    label="Building blocks"
)
