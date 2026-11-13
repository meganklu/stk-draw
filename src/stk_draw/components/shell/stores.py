from dash import dcc, html


# Stores for the whole app
app_stores = html.Div(
    id="app-stores",
    children=[
        dcc.Store(id="last-notification", data=None),
    ],
)
