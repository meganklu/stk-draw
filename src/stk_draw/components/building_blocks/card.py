from dash import html
import dash_mantine_components as dmc

from components.building_blocks.menu import bb_menu


bb_menu_card = dmc.Card(
    [
        html.Div(bb_menu, className="menu-card-header"),
        html.Div(
            dmc.Image(id="bb-image", src="", fit="contain"),
            className="card-body card-image-body",
        ),
    ],
    id="bb-menu-card",
    className="horizontal-card no-image",
    withBorder=True,
    padding=0,
)
