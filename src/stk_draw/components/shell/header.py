import dash_mantine_components as dmc
from dash_iconify import DashIconify
from settings.links import REPO_URL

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
                    children=dmc.Group(
                        [
                            dmc.Image(
                                src="/assets/stkd.svg",
                            ),
                            dmc.VisuallyHidden("stkd"),
                        ],
                        gap="xs",
                    ),
                    href="/",
                    target="_self",
                    underline="never",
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
        dmc.Group(
            children=[
                dmc.Anchor(
                    dmc.ActionIcon(
                        DashIconify(
                            icon="radix-icons:github-logo",
                            width=32,
                        ),
                        variant="transparent",
                        size="xl",
                    ),
                    href=REPO_URL,
                    target="_blank",
                ),
                dmc.ColorSchemeToggle(
                    lightIcon=dmc.Tooltip(DashIconify(icon="tabler:sun-high-filled", width=34), label="Switch to dark mode"),
                    darkIcon=dmc.Tooltip(DashIconify(icon="tabler:moon-filled", width=33), label="Switch to light mode"),
                    id="color-mode-toggle",
                    variant="transparent",
                    size="xl",
                ),
            ],
            gap="xs",
        ),
    ],
    justify="space-between",
    gap="lg",
    mb="xs",
)
