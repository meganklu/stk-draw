from dash import html
import dash_mantine_components as dmc
import dash_bio as dashbio

from components.tooltip import with_tooltip
from components.functional_groups import edit_fg_panel
from views.building_blocks import building_block_view


view_bb_panel = html.Div(
    # Updated with the current building blocks each time it opens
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
    ],
)


edit_bb_panel = html.Div(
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
)


bb_tabs = dmc.Tabs(
    [
        dmc.TabsList(
            [
                dmc.TabsTab("View", value="view"),
                with_tooltip(
                    dmc.TabsTab("Edit building block", value="edit-bb", id="edit-bb-tab"),
                    id="edit-bb-tooltip",
                    label="Select building block to edit",
                ),
                with_tooltip(
                    dmc.TabsTab("Edit functional groups", value="edit-fg", id="edit-fg-tab"),
                    id="edit-fgs-tooltip",
                    label="Select building block to edit functional groups",
                ),
            ],
            mb="xs",
            className="menu-row",
        ),
        dmc.TabsPanel(view_bb_panel, value="view"),
        dmc.TabsPanel(edit_bb_panel, value="edit-bb"),
        dmc.TabsPanel(edit_fg_panel, value="edit-fg"),
    ],
    id="bb-tabs",
    value="view",
    keepMounted=True,
    keepMountedMode="display-none",
)


# Shared by the view and edit functional groups tabs (hidden on the edit building block tab)
building_block_card = dmc.Card(
    dmc.CardSection(
        children=[
            dmc.LoadingOverlay(
                visible=True,
                id="building-block-loading-overlay",
                overlayProps={"blur": 2},
                zIndex=10,
            ),
            dmc.FloatingTooltip(
                label="",
                id="building-block-tooltip",
                disabled=True,
                multiline=True,
                offset=15,
                boxWrapperProps={"w": "100%", "h": "100%"},
                children=building_block_view,
            ),
        ],
        p="md",
        style={"flex": 1, "minHeight": 0},
    ),
    id="building-block-card",
    withBorder=True,
    padding=0,
    h="60vh",
)


building_blocks_modal = dmc.ManagedModal(
    [
        bb_tabs,
        building_block_card,
        # Save/reset all building blocks to/from the molecule (mol-building-blocks)
        dmc.Group(
            [
                dmc.Button(
                    "Reset",
                    id="reset-bbs-button",
                    variant="outline",
                    n_clicks=0,
                ),
                dmc.Button(
                    "Save",
                    id="save-bbs-button",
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
