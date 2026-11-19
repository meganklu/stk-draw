from dash import html
import dash_mantine_components as dmc

from components.common.tooltip import with_tooltip
from components.building_blocks.modal import bb_modal
from components.building_blocks.functional_groups import (
    fg_edit_modal,
    fg_factory_modal,
    fg_single_atom_modal,
)


bb_modal_stack = dmc.ModalStack(
    [
        bb_modal,
        fg_factory_modal,
        fg_single_atom_modal,
        fg_edit_modal,
    ],
    id="bb-modal-stack",
)

bb_menu = html.Div(
    [
        dmc.Group(
            children=[
                dmc.Text("Building blocks", size="lg", className="menu-label"),
                dmc.Select(
                    id="bb-menu-select",
                    className="menu-select",
                    data=[],
                    value=None,
                    placeholder="Select building block",
                    clearable=True,
                ),
                dmc.Button(
                    "Edit building blocks",
                    id="bb-modal-button",
                    n_clicks=0,
                ),
                dmc.Button(
                    "Add new building block",
                    id="bb-menu-add-button",
                    n_clicks=0,
                ),
            ],
            gap="sm",
            justify="center",
            mb="xs",
            className="menu-row",
        ),
        # dmc.Group(
        #     children=[
        #         dmc.Button(
        #             "Edit building blocks",
        #             id="bb-modal-button",
        #             n_clicks=0,
        #         ),
        #         dmc.Button(
        #             "Add new building block",
        #             id="bb-menu-add-button",
        #             n_clicks=0,
        #         ),
        #     ],
        #     gap="sm",
        #     justify="center",
        #     mb="xs",
        #     className="menu-row",
        # ),
        dmc.Group(
            children=[
                with_tooltip(
                    dmc.Button(
                        "Assign building block to vertices",
                        id="bb-assign-vertices-button",
                        n_clicks=0,
                    ),
                    id="bb-assign-vertices-tooltip",
                    label="Select building block and vertices to assign",
                ),
                with_tooltip(
                    dmc.Button(
                        "Show assigned vertices",
                        id="bb-show-vertices-button",
                        n_clicks=0,
                    ),
                    id="bb-show-vertices-tooltip",
                    label="Select building block to show assigned vertices",
                ),
                with_tooltip(
                    dmc.Button(
                        "Remove building block assignments from vertices",
                        id="bb-remove-assignment-button",
                        n_clicks=0,
                    ),
                    id="bb-remove-assignment-tooltip",
                    label="Select vertices to remove building block assignments",
                ),
            ],
            gap="sm",
            justify="center",
            className="menu-row",
        ),
        bb_modal_stack,
    ]
)
