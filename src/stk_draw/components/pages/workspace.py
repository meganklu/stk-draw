from dash import html
import dash_mantine_components as dmc

from components.building_blocks.card import bb_card
from components.shell.rail import RAIL_WIDTH, rail, workspace_upload
from components.stk_molecule.card import mol_card
from components.topology_graph.card import graph_card
from components.topology_types.coming_soon import coming_soon


cards_splitter = dmc.Splitter(
    id="cards-splitter",
    attributes={"handle": {"aria-label": "Resize building blocks card"}},
    orientation="vertical",
    children=[
        dmc.SplitterPane(
            bb_card,
            # Fixed size that fits the menu at any window height
            defaultSize="8rem",
            # Height of the card's menu, below which the pane would scroll
            collapseThreshold="6.75rem",
            collapsible=True,
        ),
        dmc.SplitterPane(
            dmc.Splitter(
                id="views-splitter",
                attributes={
                    "handle": {
                        "aria-label": "Resize topology graph and molecule cards"
                    }
                },
                children=[
                    dmc.SplitterPane(
                        graph_card,
                        defaultSize=50,
                        collapseThreshold=25,
                        collapsible=True,
                    ),
                    dmc.SplitterPane(
                        mol_card,
                        defaultSize=50,
                        collapseThreshold=20,
                        collapsible=True,
                    ),
                ],
            ),
            id="views-pane",
            defaultSize=100, # height of the pane determined by css (fill window)
            min=60,
            collapsible=False,
        ),
    ],
)


# Sized in styles.css: fills the remaining window height on
# desktop, replaced by stacked cards on smaller screens
workspace = dmc.Splitter(
    id="workspace",
    attributes={"handle": {"aria-label": "Show or hide icon rail"}},
    children=[
        dmc.SplitterPane(
            rail,
            # Only one width fits the icons, so the handle just shows or
            # hides the rail
            defaultSize=RAIL_WIDTH,
            min=RAIL_WIDTH,
            max=RAIL_WIDTH,
            collapsible=True,
        ),
        dmc.SplitterPane(
            cards_splitter,
            defaultSize=100,
            collapsible=False,
        ),
    ],
)


# The page at every path except the other pages': the workspace for the
# open topology type, or a placeholder for types that can't be built yet,
# under an overlay that opens workspace files dropped on it.
# Shown and hidden by callbacks/shell/navigation.py, and kept mounted while
# hidden so the views keep their state
workspace_page = html.Div(
    [
        workspace,
        coming_soon,
        # Drop a workspace file (.json) anywhere on the page to open it
        # (overlay not wrapped around the cards to prevent rendering issues)
        workspace_upload(
            "workspace-drop",
            None,
            disable_click=True,
            className="workspace-drop-zone",
            # Added to className while a file is dragged over it
            className_active="workspace-drop-active",
        ),
    ],
    id="workspace-page",
    className="workspace-drop-section",
)
