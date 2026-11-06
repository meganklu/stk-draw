from dash import html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from components.tooltip import with_tooltip
from views.functional_groups import functional_group_view
from stk_utils.functional_group_factories import fg_factory_options


def atom_role_select(label, select_id, placeholder, mb=None, required=False):
    return dmc.MultiSelect(
        label=label,
        id=select_id,
        data=[],
        value=[],
        clearable=True,
        placeholder=placeholder,
        required=required,
        mb=mb,
        style={"display": "none"},
    )


add_fg_factory_menu = html.Div(
    children=[
        dmc.Box(
            dmc.Select(
                id="fg-factory-select",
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
        atom_role_select("Bonders", "bonders-select", "Select bonders", mb="xs", required=True),
        atom_role_select("Deleters", "deleters-select", "Select deleters", mb="xs"),
        atom_role_select("Placers", "placers-select", "Select placers"),
    ],
)


fg_factory_card = dmc.Card(
    html.Div(
        dmc.Image(id="fg-factory-image", src="", fit="contain"),
        className="card-body card-image-body",
        style={"aspectRatio": "1 / 1"},
    ),
    id="fg-factory-image-card",
    withBorder=True,
    padding=0,
)


add_fg_factory_modal = dmc.ManagedModal(
    [
        html.Div(
            children=dmc.Grid(
                [
                    dmc.GridCol(add_fg_factory_menu, span={"base": 12, "sm": 7}),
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
                    id="add-fg-factory-save-button",
                    n_clicks=0,
                ),
                id="add-fg-factory-save-tooltip",
                label="Input SMARTS string and select bonders to add functional group factory",
            ),
            className="modal-footer",
            justify="flex-end",
        ),
    ],
    id="add-fg-factory-modal",
    title="Add functional group factory",
    size=800,
    centered=True,
)


add_single_atom_fg_menu = dmc.Group(
    # Updated with the current building blocks
    children=[
        dmc.Select(
            label="Atom",
            required=True,
            placeholder="Select atom",
            id="single-atom-fg-select",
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
            id="single-atom-fg-quantity-input",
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


add_single_atom_fg_card = dmc.Card(
    html.Div(
        dmc.Image(id="single-atom-fg-image", src="", fit="contain"),
        className="card-body card-image-body",
        style={"aspectRatio": "5 / 3"},
    ),
    id="single-atom-fg-image-card",
    withBorder=True,
    padding=0,
)


add_single_atom_fg_modal = dmc.ManagedModal(
    [
        html.Div(
            children=[
                add_single_atom_fg_menu,
                add_single_atom_fg_card
            ],
        ),
        dmc.Group(
            with_tooltip(
                dmc.Button(
                    "Add",
                    id="add-single-atom-fg-save-button",
                    n_clicks=0,
                ),
                id="add-single-atom-fg-save-tooltip",
                label="Select atom and enter quantity to add single atom functional group(s)",
            ),
            className="modal-footer",
            justify="flex-end",
        ),
    ],
    id="add-single-atom-fg-modal",
    title="Add single atom functional group",
    size=800,
    centered=True,
)


add_fg_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Add new functional group",
                id="add-fg-dropdown-button",
                rightSection=DashIconify(icon="radix-icons:chevron-down"),
            ),
            boxWrapperProps={"w": "100%"},
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Add functional group factory", id="add-fg-factory-button", n_clicks=0),
                dmc.MenuItem("Add SMARTS functional group factory", id="add-smarts-fg-factory-button", n_clicks=0),
                dmc.MenuDivider(),
                dmc.MenuItem("Add single atom functional group", id="add-single-atom-fg-button", n_clicks=0),
            ],
        ),
    ],
    id="add-fg-dropdown",
    position="bottom-start",
)


select_fg_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Select functional group atoms",
                id="select-fg-dropdown-button",
                rightSection=DashIconify(icon="radix-icons:chevron-down"),
            ),
            boxWrapperProps={"w": "100%"},
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Select atoms", id="select-fg-atoms-button", n_clicks=0),
                dmc.MenuItem("Select bonders", id="select-fg-bonders-button", n_clicks=0),
                dmc.MenuItem("Select deleters", id="select-fg-deleters-button", n_clicks=0),
                dmc.MenuItem("Select placers", id="select-fg-placers-button", n_clicks=0),
                dmc.MenuDivider(),
                dmc.MenuItem("Deselect", id="deselect-fg-atoms-button", n_clicks=0),
            ]
        ),
    ],
    id="select-fg-dropdown",
    position="bottom-start",
)


edit_fg_modal = dmc.ManagedModal(
    [
        html.Div(
            children=[
                dmc.Group(
                    children=[
                        dmc.Select(
                            id="fg-select",
                            className="menu-select",
                            data=[],
                            placeholder="Select functional group",
                            clearable=True,
                        ),
                        add_fg_dropdown,
                        with_tooltip(
                            dmc.Button(
                                "Delete functional group",
                                id="delete-fg-button",
                                n_clicks=0,
                            ),
                            id="delete-fg-tooltip",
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
                            select_fg_dropdown,
                            id="select-fg-tooltip",
                            label="Select functional group to select atoms",
                        ),
                        with_tooltip(
                            dmc.Button(
                                "Edit functional group",
                                id="edit-fg-button",
                                n_clicks=0,
                            ),
                            id="edit-fg-tooltip",
                            label="Select a functional group to edit",
                        ),
                    ],
                    gap="sm",
                    justify="center",
                    mb="xs",
                    className="menu-row",
                ),
                dmc.Card(
                    dmc.CardSection(
                        functional_group_view,
                        p="md",
                        style={"flex": 1, "minHeight": 0},
                    ),
                    id="functional-group-card",
                    withBorder=True,
                    padding=0,
                    h="60vh",
                ),
            ],
        ),
        dmc.Group(
            [
                dmc.Button(
                    "Reset",
                    id="reset-edit-fg-button",
                    variant="outline",
                    n_clicks=0,
                ),
                dmc.Button(
                    "Save",
                    id="save-edit-fg-button",
                    n_clicks=0,
                ),
            ],
            className="modal-footer",
            justify="space-between",
        ),
    ],
    id="edit-fg-modal",
    title="Edit functional groups",
    size=1140,
    centered=True,
)
