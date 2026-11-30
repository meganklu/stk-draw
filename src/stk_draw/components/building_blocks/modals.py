from dash import html
import dash_mantine_components as dmc
import dash_bio as dashbio

from components.common.tooltip import with_tooltip
from components.building_blocks.functional_groups import fg_edit_panel
from components.building_blocks.view import bb_view


BB_IMAGE_WIDTH = 200
BB_IMAGE_HEIGHT = 150


def bb_set_active_card(bb, image):
    """A card with the building block's image (None if it has no atoms) and its active switch."""
    if image:
        picture = dmc.Image(src=image, w=BB_IMAGE_WIDTH, h=BB_IMAGE_HEIGHT, fit="contain")
    else:
        picture = dmc.Center(
            dmc.Text("No molecule", c="dimmed", size="sm"),
            w=BB_IMAGE_WIDTH,
            h=BB_IMAGE_HEIGHT,
        )
    # Building blocks without a molecule are never used
    has_mol = bool(bb["mol"])
    active = has_mol and bb["active"]
    return dmc.Card(
        [
            dmc.CardSection(dmc.Center(picture), p="xs"),
            dmc.Switch(
                id={"type": "graph-set-active-switch", "bb": bb["name"]},
                label=bb["name"],
                size="md",
                withThumbIndicator=False,
                checked=active,
                disabled=not has_mol,
            ),
        ],
        id={"type": "bb-set-active-card", "bb": bb["name"]},
        withBorder=True,
        padding="sm",
        # Outline color from the card status styles (kept in sync by a callback)
        **{"data-status": "primary" if active else "default"},
    )


def bb_set_active_switches(bbs, images, direct_assigned=False):
    """images has one image data URI per building block (None if it has no atoms)."""
    children = []
    if direct_assigned:
        # stk only uses the active building blocks when no vertex is assigned
        children.append(
            dmc.Alert(
                "Vertices have direct building block assignments. Remove these to use indirect assignments.",
                title="Warning",
                color="yellow",
                variant="light",
            )
        )
    children.append(
        dmc.SimpleGrid(
            [bb_set_active_card(bb, image) for bb, image in zip(bbs, images)],
            cols={"base": 1, "sm": 2, "md": 3},
            spacing="sm",
        )
    )
    return dmc.Stack(children, gap="sm")


bb_set_active_modal = dmc.Modal(
    [
        # Filled with the current building blocks each time it opens
    ],
    id="bb-set-active-modal",
    title="Set active building blocks",
    size="xl",
    opened=False,
    centered=True,
)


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
            height="55vh",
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
    size="xl",
    centered=True,
)
