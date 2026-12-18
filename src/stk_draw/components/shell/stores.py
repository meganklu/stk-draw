from dash import dcc, html

from settings.hotkeys import HOTKEYS


# Stores for the whole app
app_stores = html.Div(
    id="app-stores",
    children=[
        dcc.Store(id="last-notification", data=None),
        # Read once on load by assets/hotkeys.js to bind the hotkeys
        dcc.Store(id="hotkeys", data=HOTKEYS),
        # Whether the graph and molecule views' cameras move together
        dcc.Store(id="sync-views", data=False),
    ],
)
