"""
App
=========


Plotly Dash app set up, layout, callback imports, and initialization.
"""

import callbacks  # noqa: F401
import dash
from dash import Dash, dcc, html
import dash_mantine_components as dmc
from components.building_blocks.stores import bb_stores
from components.shell.footer import footer
from components.shell.header import header
from components.shell.nav_drawer import nav_drawer
from components.shell.stores import app_stores
from components.stk_molecule.stores import mol_stores
from components.topology_graph.stores import graph_stores
from components.pages.terms import terms_page
from components.pages.workspace import workspace_page
from settings.theme import THEME

scripts = [
    "https://unpkg.com/hotkeys-js@4.1.2/dist/hotkeys-js.min.js",
]

stylesheets = [
    "https://fonts.googleapis.com/css2?family=Ubuntu+Mono:ital,wght@0,400;0,700;1,400;1,700&family=Ubuntu+Sans:ital,wght@0,100..800;1,100..800&display=swap",
]

# GUI setup
dash._dash_renderer._set_react_version("19.2.4")
app = Dash(
    __name__,
    title="stk-draw",
    external_scripts=scripts,
    external_stylesheets=stylesheets,
)
# Use the SVG favicon link (Dash only detects assets/favicon.ico)
app.index_string = app.index_string.replace(
    "{%favicon%}",
    f'<link rel="icon" type="image/svg+xml" href="{app.get_asset_url("stkd.svg")}">',
)
dmc.pre_render_color_scheme()
server = app.server


# App Layout
app.layout = dmc.MantineProvider(
    theme=THEME,
    defaultColorScheme="auto",
    children=html.Div([
        # The open topology type (e.g., /cage)
        dcc.Location(id="url", refresh=False),
        app_stores,
        graph_stores,
        mol_stores,
        bb_stores,
        dmc.NotificationContainer(
            id="notifications",
            position="top-right",
            withAutoCloseProgress=True,
            layout="stacked",
            limit=25,
        ),
        dmc.Container(
            fluid=True,
            py="xs",
            id="app-container",
            # set by the page shown, in callbacks/shell/navigation.py
            className="app-container",
            children=[
                nav_drawer,
                header,
                # both pages stay mounted, with only the open one shown
                workspace_page,
                terms_page,
            ],
        ),
        # Outside the app container, which fills the window viewport
        # on desktop (footer sits just below it and is reached by scrolling)
        dmc.Container(
            fluid=True,
            pb="xs",
            children=footer,
        ),
    ]),
)

if __name__ == "__main__":
    app.run(debug=True)
    # app.run(debug=False,port=8080,host="0.0.0.0") # Deploy on local network
