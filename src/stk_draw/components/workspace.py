import dash_mantine_components as dmc

from components.building_blocks.card import bb_card
from components.stk_molecule.card import mol_card
from components.topology_graph.card import graph_card


# Sized in styles.css: fills the remaining window height on
# desktop, replaced by stacked cards on smaller screens
workspace = dmc.Splitter(
    id="workspace",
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
                children=[
                    dmc.SplitterPane(
                        graph_card,
                        defaultSize=50,
                        collapseThreshold=20,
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
