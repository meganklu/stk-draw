from dash import html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from components.common.tooltip import with_tooltip
from components.building_blocks.modals import (
    bb_set_active_modal,
    bb_modal,
    bb_source_confirm_modal,
)
from components.building_blocks.functional_groups import (
    fg_edit_modal,
    fg_factory_modal,
    fg_single_atom_modal,
)


bb_assign_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Assign building blocks to vertices",
                id="bb-assign-button",
                rightSection=DashIconify(icon="tabler:chevron-down", width=16),
            ),
            boxWrapperProps={"w": "100%"},
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuLabel("Indirect"),
                dmc.MenuItem(
                    "Set active building blocks",
                    id="bb-set-active-modal-button",
                    n_clicks=0,
                ),
                dmc.MenuDivider(),
                dmc.MenuLabel("Direct"),
                with_tooltip(
                    dmc.MenuItem(
                        "Assign building block to vertices",
                        id="bb-assign-vertices-button",
                        n_clicks=0,
                    ),
                    id="bb-assign-vertices-tooltip",
                    label="Select building block and vertices to assign",
                    position="right",
                    full_width=True,
                ),
                with_tooltip(
                    dmc.MenuItem(
                        "Show assigned vertices",
                        id="bb-show-vertices-button",
                        n_clicks=0,
                    ),
                    id="bb-show-vertices-tooltip",
                    label="Select building block to show assigned vertices",
                    position="right",
                    full_width=True,
                ),
                with_tooltip(
                    dmc.MenuItem(
                        "Remove building block assignments from vertices",
                        id="bb-remove-assignment-button",
                        n_clicks=0,
                    ),
                    id="bb-remove-assignment-tooltip",
                    label="Select vertices to remove building block assignments",
                    position="right",
                    full_width=True,
                ),
            ]
        ),
    ],
    id="bb-assign-dropdown",
    position="bottom-start",
    keepMounted=True,
)


bb_modal_stack = dmc.ModalStack(
    [
        bb_modal,
        bb_source_confirm_modal,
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
                dmc.Title("Building blocks", order=3, className="menu-label"),
                dmc.Select(
                    id="bb-menu-select",
                    **{"aria-label": "Building block"},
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
            justify="flex-start",
            mb="xs",
            className="menu-row",
        ),
        dmc.Group(
            children=[
                bb_assign_dropdown,
            ],
            gap="sm",
            justify="center",
            className="menu-row",
        ),
        bb_set_active_modal,
        bb_modal_stack,
    ]
)
