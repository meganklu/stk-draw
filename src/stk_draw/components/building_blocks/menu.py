from dash import html
import dash_mantine_components as dmc

from components.building_blocks.modal import building_blocks_modal
from components.building_blocks.functional_groups import (
    add_fg_factory_modal,
    add_single_atom_fg_modal,
)


bb_modal_stack = dmc.ModalStack(
    [
        building_blocks_modal,
        add_fg_factory_modal,
        add_single_atom_fg_modal,
    ],
    id="bb-modal-stack",
)

bb_menu = html.Div(
    [
        dmc.Group(
            children=[
                html.Div("Building blocks", className="menu-label"),
                dmc.Select(
                    id="menu-bb-select",
                    className="menu-select",
                    data=[],
                    value=None,
                    placeholder="Select building block",
                    clearable=True,
                ),
            ],
            gap="sm",
            justify="center",
            mb="xs",
            className="menu-row",
        ),
        dmc.Group(
            children=[
                dmc.Button(
                    "Edit building blocks",
                    id="edit-bbs-button",
                    n_clicks=0,
                ),
                dmc.Button(
                    "Add new building block",
                    id="menu-add-bb-button",
                    n_clicks=0,
                ),
            ],
            gap="sm",
            justify="center",
            className="menu-row",
        ),
        bb_modal_stack,
    ]
)
