import dash_mantine_components as dmc
from dash_iconify import DashIconify

header = dmc.Group(
    children=[
        dmc.Group(
            children=[
                dmc.Burger(
                    id="nav-drawer-burger-button",
                    opened=False,
                    size="md",
                ),
                dmc.Anchor(
                    dmc.Title(
                        "stkd",
                        className="logo",
                        **{"data-text": "stkd"},
                    ),
                    href="/",
                    underline = "never",
                ),
            ],
            gap="xs",
        ),
        dmc.TextInput(
            id="graph-name-input",
            placeholder="topology_graph",
            value="",
            size="lg",
            debounce=True,  # save on enter or blur
            style={"flex": 1},
        ),
        dmc.ColorSchemeToggle(
            lightIcon=dmc.Tooltip(DashIconify(icon="radix-icons:sun", width=25), label="Switch to dark mode"),
            darkIcon=dmc.Tooltip(DashIconify(icon="radix-icons:moon", width=25), label="Switch to light mode"),
            id="color-mode-toggle",
            variant="filled",
            size="xl",
        ),
    ],
    justify="space-between",
    gap="xl",
    mb="xs",
)
