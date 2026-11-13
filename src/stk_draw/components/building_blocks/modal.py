from dash import html
import dash_mantine_components as dmc
import dash_bio as dashbio

from components.common.tooltip import with_tooltip
from components.building_blocks.functional_groups import fg_edit_panel
from components.building_blocks.view import bb_view


bb_view_panel = html.Div(
    # Updated with the current building blocks each time it opens
    children=[
        dmc.Group(
            children=[
                dmc.Select(
                    id="bb-modal-select",
                    className="menu-select",
                    data=[],
                    value=None,
                    placeholder="Select building block",
                    clearable=True,
                ),
                dmc.Button(
                    "Add new building block",
                    id="bb-add-button",
                    n_clicks=0,
                ),
                with_tooltip(
                    dmc.Button(
                        "Delete building block",
                        id="bb-delete-button",
                        n_clicks=0,
                    ),
                    id="bb-delete-tooltip",
                    label="Select building block to delete",
                ),
                with_tooltip(
                    dmc.Button(
                        "New conformer",
                        id="bb-new-conformer-button",
                        n_clicks=0,
                    ),
                    id="bb-new-conformer-tooltip",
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


bb_edit_panel = html.Div(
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
            id="bb-jsme-editor",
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
                    dmc.TabsTab("Edit building block", value="edit-bb", id="bb-edit-tab"),
                    id="bb-edit-tab-tooltip",
                    label="Select building block to edit",
                ),
                with_tooltip(
                    dmc.TabsTab("Edit functional groups", value="edit-fg", id="fg-edit-tab"),
                    id="fg-edit-tab-tooltip",
                    label="Select building block to edit functional groups",
                ),
            ],
            mb="xs",
            className="menu-row",
        ),
        dmc.TabsPanel(bb_view_panel, value="view"),
        dmc.TabsPanel(bb_edit_panel, value="edit-bb"),
        dmc.TabsPanel(fg_edit_panel, value="edit-fg"),
    ],
    id="bb-tabs",
    value="view",
    keepMounted=True,
    keepMountedMode="display-none",
)


# Shared by the view and edit functional groups tabs (hidden on the edit building block tab)
bb_view_card = dmc.Card(
    dmc.CardSection(
        children=[
            dmc.LoadingOverlay(
                visible=True,
                id="bb-loading-overlay",
                overlayProps={"blur": 2},
                zIndex=10,
            ),
            dmc.FloatingTooltip(
                label="",
                id="bb-view-tooltip",
                disabled=True,
                multiline=True,
                offset=15,
                boxWrapperProps={"w": "100%", "h": "100%"},
                children=bb_view,
            ),
        ],
        p="md",
        style={"flex": 1, "minHeight": 0},
    ),
    id="bb-view-card",
    withBorder=True,
    padding=0,
    h="60vh",
)


bb_modal = dmc.ManagedModal(
    [
        bb_tabs,
        bb_view_card,
    ],
    id="bb-modal",
    title="Building blocks",
    size=1140,
    centered=True,
)
