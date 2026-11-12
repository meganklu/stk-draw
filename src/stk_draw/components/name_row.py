import dash_mantine_components as dmc
from dash_iconify import DashIconify


name_row = dmc.Group(
    children=[
        dmc.TextInput(
            id="name-input",
            placeholder="topology_graph",
            value="",
            size="lg",
            debounce=True,  # save on enter or blur
            style={"flex": 1},
        ),
        dmc.ColorSchemeToggle(
            lightIcon=dmc.Tooltip(DashIconify(icon="radix-icons:sun"), label="Switch to dark mode"),
            darkIcon=dmc.Tooltip(DashIconify(icon="radix-icons:moon"), label="Switch to light mode"),
            id="color-mode-toggle",
            size="xl",
        ),
    ],
    justify="space-between",
    gap="xl",
    mb="xs",
)
