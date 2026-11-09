from dash import html
import dash_mantine_components as dmc
import dash_bio as dashbio

from components.tooltip import with_tooltip
from views.building_blocks import building_block_view


building_blocks_modal = dmc.ManagedModal(
    [
        # Updated with the current building blocks each time it opens
        html.Div(
            children=[
                dmc.Group(
                    children=[
                        dmc.Select(
                            id="bb-select",
                            className="menu-select",
                            data=[],
                            value=None,
                            placeholder="Select building block",
                            clearable=True,
                        ),
                        dmc.Button(
                            "Add new building block",
                            id="add-bb-button",
                            n_clicks=0,
                        ),
                        with_tooltip(
                            dmc.Button(
                                "Delete building block",
                                id="delete-bb-button",
                                n_clicks=0,
                            ),
                            id="delete-bb-tooltip",
                            label="Select building block to delete",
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
                            dmc.Button(
                                "Edit building block",
                                id="edit-bb-button",
                                n_clicks=0,
                            ),
                            id="edit-bb-tooltip",
                            label="Select building block to edit",
                        ),
                        with_tooltip(
                            dmc.Button(
                                "Edit functional groups",
                                id="edit-fgs-button",
                                n_clicks=0,
                            ),
                            id="edit-fgs-tooltip",
                            label="Select building block to edit functional groups",
                        ),
                        with_tooltip(
                            dmc.Button(
                                "New conformer",
                                id="new-conformer-button",
                                n_clicks=0,
                            ),
                            id="new-conformer-tooltip",
                            label="Select building block to generate new conformer",
                        ),
                    ],
                    gap="sm",
                    justify="center",
                    mb="xs",
                    className="menu-row",
                ),
                dmc.Card(
                    dmc.CardSection(
                        children=[
                            dmc.LoadingOverlay(
                                visible=True,
                                id="building-block-loading-overlay",
                                overlayProps={"blur": 2},
                                zIndex=10,
                            ),
                            building_block_view,
                        ],
                        p="md",
                        style={"flex": 1, "minHeight": 0},
                    ),
                    id="building-block-card",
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
                    id="reset-building-blocks-button",
                    variant="outline",
                    n_clicks=0,
                ),
                dmc.Button(
                    "Save",
                    id="save-building-blocks-button",
                    n_clicks=0,
                ),
            ],
            className="modal-footer",
            justify="space-between",
        ),
    ],
    id="building-blocks-modal",
    title="Building blocks",
    size=1140,
    centered=True,
)


edit_bb_modal = dmc.ManagedModal(
    [
        html.Div(
            children=[
                dmc.TextInput(
                    id="bb-name-input",
                    label="Name",
                    placeholder="bb",
                    value="",
                    debounce=True,  # save on enter or blur
                    mb="xs",
                ),
                dmc.TextInput(
                    id="bb-smiles-input",
                    label="SMILES",
                    placeholder="SMILES",
                    value="",
                    debounce=True,  # save on enter or blur
                    mb="xs",
                ),
                dashbio.Jsme(
                    id="jsme-editor",
                    width="100%",
                    height="60vh",
                    smiles="",
                    eventSmiles="",
                ),
            ],
        ),
        dmc.Group(
            [
                dmc.Button(
                    "Reset",
                    id="reset-edit-bb-button",
                    variant="outline",
                    n_clicks=0,
                ),
                dmc.Button(
                    "Save",
                    id="save-edit-bb-button",
                    n_clicks=0,
                ),
            ],
            className="modal-footer",
            justify="space-between",
        ),
    ],
    id="edit-bb-modal",
    title="Edit building block",
    size=1140,
    centered=True,
)
