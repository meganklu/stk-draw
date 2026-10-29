import dash_bootstrap_components as dbc

from components.menu import bb_menu, graph_menu, mol_menu
from views.topology_graph import topology_graph_view
from views.stk_molecule import stk_molecule_view

bb_menu_card = dbc.Card(
    dbc.Row(
        [
            dbc.Col(
                dbc.CardBody(
                    bb_menu
                ),
                md=8,
                xs=12,
                align="center",
            ),
            dbc.Col(
                dbc.CardImg(
                    id="bb-image",
                    src="/assets/placeholder286x180.png",
                    class_name="img-fluid rounded",
                ),
                md=4,
                xs=12,
                align="center",
                class_name="bb-img-col",
            ),
        ],
        class_name="g-0",
    ),
    id="bb-menu-card",
    outline=True,
    color="primary",
    class_name="mb-2 gy-2"
)

topology_graph_card = dbc.Card(
    [
        dbc.CardHeader(
            graph_menu,
            class_name="menu-card-header"
        ),
        dbc.CardBody(
            [topology_graph_view],
            style={"minHeight": 0},
        ),
    ],
    id="topology-graph-card",
    class_name="h-100",
    outline=True,
)

stk_molecule_card = dbc.Card(
    [
        dbc.CardHeader(
            mol_menu,
            class_name="menu-card-header"
        ),
        dbc.CardBody(
            [stk_molecule_view],
            style={"minHeight": 0},
        ),
    ],
    id="stk-molecule-card",
    class_name="h-100",
    outline=True,
)
