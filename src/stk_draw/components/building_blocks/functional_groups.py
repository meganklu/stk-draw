from dash import html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from components.common.tooltip import with_tooltip
from settings.atom_colors import HIGHLIGHT_THEME_COLORS
from stk_utils.functional_group_factories import fg_factory_options


def atom_select_row(
    key,
    label,
    select_id,
    switch_id,
    row_id=None,
    header=False,
    required=False,
    style=None,
):
    """
    A multiselect of atom ids with a switch to highlight them in the drawing,
    in the highlight color of `key` ("atoms", "bonders", "deleters" or
    "placers"). The header row has a "Highlight" label over the switch column
    and in line with the select's label.
    """
    switch = dmc.Switch(
        id=switch_id,
        checked=True,
        # Same theme color as the highlight in the drawing
        color=HIGHLIGHT_THEME_COLORS[key],
        size="lg",
        withThumbIndicator=False,
        mb=4,  # line up with the input rather than its label
        **{"aria-label": f"Highlight {label.lower()}"},
    )
    grid = dmc.Grid(
        [
            dmc.GridCol(
                dmc.MultiSelect(
                    label=label,
                    id=select_id,
                    data=[],
                    value=[],
                    clearable=True,
                    searchable=True,
                    required=required,
                    placeholder=f"Select {label.lower()}",
                ),
                # Fill the row beside the switch (same width in every row)
                span="auto",
            ),
            dmc.GridCol(
                dmc.Stack(
                    [
                        # Styled like the select's label
                        dmc.Text("Highlight", size="sm", fw=600),
                        switch,
                    ]
                    if header
                    else switch,
                    gap=6,
                    align="center",
                    # Same width in every row, so the selects are the same size
                    w="4.5rem",
                ),
                span="content",
            ),
        ],
        align="flex-end",
        gap="sm",
        mb="xs",
    )
    if row_id is None:
        return grid
    return html.Div(grid, id=row_id, style=style)


# Factory row key -> label
FG_FACTORY_ROWS = {
    "bonders": "Bonders",
    "deleters": "Deleters",
    "placers": "Placers",
}


fg_factory_menu = html.Div(
    children=[
        dmc.Box(
            dmc.Select(
                id="fg-factory-select",
                **{"aria-label": "Functional group factory"},
                data=fg_factory_options(),
                value=None,
                placeholder="Select functional group factory",
                clearable=True,
                searchable=True,
            ),
            mb="xs",
        ),
        dmc.Box( # TODO: add SMARTS info
            dmc.TextInput(
                id="fg-string-input",
                label="SMARTS string",
                placeholder="SMARTS string",
                value="",
                debounce=True,  # save on enter or blur
                # Only the SMARTS factory has an editable string
                readOnly=True,
                required=False,
            ),
            id="fg-string-row",
            mb="xs",
            style={"display": "none"},
        ),
        *[
            atom_select_row(
                key,
                label,
                select_id=f"{key}-select",
                switch_id=f"{key}-highlight-switch",
                row_id=f"{key}-row",
                header=(i == 0),
                required=(key == "bonders"),
                style={"display": "none"},  # shown once a factory is selected
            )
            for i, (key, label) in enumerate(FG_FACTORY_ROWS.items())
        ],
    ],
)


fg_factory_card = dmc.Card(
    html.Div(
        dmc.Image(
            id="fg-factory-image",
            src=None,
            fit="contain",
            alt="Drawing of the functional group with atom numbers",
        ),
        className="card-body card-image-body",
        style={"aspectRatio": "1 / 1"},
    ),
    id="fg-factory-image-card",
    withBorder=True,
    padding=0,
)


fg_factory_modal = dmc.ManagedModal(
    [
        html.Div(
            children=dmc.Grid(
                [
                    dmc.GridCol(fg_factory_menu, span={"base": 12, "sm": 7}),
                    dmc.GridCol(fg_factory_card, span={"base": 12, "sm": 5}),
                ],
                align="center",
                justify="center",
            ),
        ),
        dmc.Group(
            with_tooltip(
                dmc.Button(
                    "Add",
                    id="fg-factory-add-button",
                    n_clicks=0,
                ),
                id="fg-factory-add-tooltip",
                label="Input SMARTS string and select bonders to add functional group factory",
            ),
            className="modal-footer",
            justify="flex-end",
        ),
    ],
    id="fg-factory-modal",
    title="Add functional group factory",
    size="lg",
    centered=True,
)


fg_single_atom_menu = dmc.Group(
    # Updated with the current building blocks
    children=[
        dmc.Select(
            label="Atom",
            required=True,
            placeholder="Select atom",
            id="fg-single-atom-select",
            className="menu-select",
            data=[],
            value=None,
            searchable=True,
            clearable=True,
        ),
        dmc.NumberInput(
            label="Quantity",
            required=True,
            placeholder="Enter number of functional groups",
            id="fg-single-atom-quantity-input",
            value=1,
            min=1,
            startValue=1,
            allowNegative=False,
            allowDecimal=False,
        )
    ],
    gap="sm",
    className="menu-row",
    mb="xs",
)


fg_single_atom_card = dmc.Card(
    html.Div(
        dmc.Image(
            id="fg-single-atom-image",
            src=None,
            fit="contain",
            alt="Drawing of the building block with atom numbers",
        ),
        className="card-body card-image-body",
        style={"aspectRatio": "5 / 3"},
    ),
    id="fg-single-atom-image-card",
    withBorder=True,
    padding=0,
)


fg_single_atom_modal = dmc.ManagedModal(
    [
        html.Div(
            children=[
                fg_single_atom_menu,
                fg_single_atom_card
            ],
        ),
        dmc.Group(
            with_tooltip(
                dmc.Button(
                    "Add",
                    id="fg-single-atom-add-button",
                    n_clicks=0,
                ),
                id="fg-single-atom-add-tooltip",
                label="Select atom and enter quantity to add single atom functional group(s)",
            ),
            className="modal-footer",
            justify="flex-end",
        ),
    ],
    id="fg-single-atom-modal",
    title="Add single atom functional group",
    size="lg",
    centered=True,
)


# Functional group key/highlight kind -> label
FG_EDIT_ROWS = {
    "atoms": "Atoms",
    "bonders": "Bonders",
    "deleters": "Deleters",
    "placers": "Placers",
}


fg_edit_menu = html.Div(
    children=[
        atom_select_row(
            key,
            label,
            select_id={"type": "fg-edit-select", "key": key},
            switch_id={"type": "fg-edit-highlight-switch", "key": key},
            header=(i == 0),
            required=(key == "atoms" or key == "bonders"),
        )
        for i, (key, label) in enumerate(FG_EDIT_ROWS.items())
    ],
)


fg_edit_card = dmc.Card(
    html.Div(
        dmc.Image(
            id="fg-edit-image",
            src=None,
            fit="contain",
            alt="Drawing of the building block with atom numbers",
        ),
        className="card-body card-image-body",
        style={"aspectRatio": "5 / 3"},
    ),
    id="fg-edit-image-card",
    withBorder=True,
    padding=0,
)


fg_edit_modal = dmc.ManagedModal(
    [
        html.Div(
            children=dmc.Grid(
                [
                    dmc.GridCol(fg_edit_menu, span={"base": 12, "sm": 5}),
                    dmc.GridCol(fg_edit_card, span={"base": 12, "sm": 7}),
                ],
                align="center",
                justify="center",
            ),
        ),
        dmc.Group(
            with_tooltip(
                dmc.Button(
                    "Save",
                    id="fg-edit-save-button",
                    n_clicks=0,
                ),
                id="fg-edit-save-tooltip",
                label="Select atoms and bonders to save functional group",
            ),
            className="modal-footer",
            justify="flex-end",
        ),
    ],
    id="fg-edit-modal",
    title="Edit functional group",
    size="xl",
    centered=True,
)


fg_add_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Add new functional group",
                id="fg-add-dropdown-button",
                rightSection=DashIconify(icon="tabler:chevron-down", width=16),
            ),
            boxWrapperProps={"w": "100%"},
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Add functional group factory", id="fg-factory-modal-button", n_clicks=0),
                dmc.MenuItem("Add SMARTS functional group factory", id="fg-smarts-factory-modal-button", n_clicks=0),
                dmc.MenuDivider(),
                dmc.MenuItem("Add single atom functional group", id="fg-single-atom-modal-button", n_clicks=0),
            ],
        ),
    ],
    id="fg-add-dropdown",
    position="bottom-start",
)


fg_select_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Select functional group atoms",
                id="fg-select-dropdown-button",
                rightSection=DashIconify(icon="tabler:chevron-down", width=16),
            ),
            boxWrapperProps={"w": "100%"},
        ),
        dmc.MenuDropdown(
            [
                *[
                    dmc.MenuItem(
                        f"Select {key}",
                        id={"type": "fg-select-atoms-button", "key": key},
                        n_clicks=0,
                    )
                    for key in ("atoms", "bonders", "deleters", "placers")
                ],
                dmc.MenuDivider(),
                dmc.MenuItem("Deselect", id="fg-deselect-atoms-button", n_clicks=0),
            ]
        ),
    ],
    id="fg-select-dropdown",
    position="bottom-start",
)


fg_edit_panel = html.Div(
    children=[
        dmc.Group(
            children=[
                dmc.Select(
                    id="fg-select",
                    **{"aria-label": "Functional group"},
                    className="menu-select",
                    data=[],
                    placeholder="Select functional group",
                    clearable=True,
                ),
                fg_add_dropdown,
                with_tooltip(
                    dmc.Button(
                        "Delete functional group",
                        id="fg-delete-button",
                        n_clicks=0,
                    ),
                    id="fg-delete-tooltip",
                    label="Select functional group to delete",
                ),
            ],
            gap="sm",
            justify="center",
            mb="xs",
            className="menu-row",
        ),
        dmc.Group(
            children=[
                with_tooltip(
                    fg_select_dropdown,
                    id="fg-select-tooltip",
                    label="Select functional group to select atoms",
                ),
                with_tooltip(
                    dmc.Button(
                        "Edit functional group",
                        id="fg-edit-button",
                        n_clicks=0,
                    ),
                    id="fg-edit-tooltip",
                    label="Select a functional group to edit",
                ),
            ],
            gap="sm",
            justify="center",
            mb="xs",
            className="menu-row",
        ),
    ],
)
