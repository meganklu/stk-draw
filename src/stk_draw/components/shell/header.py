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
                    **{"aria-label": "Open navigation"},
                ),
                dmc.Anchor(
                    children=dmc.Group(
                        [
                            # The link's label names it
                            dmc.Image(src="/assets/stkd.svg", alt=""),
                        ],
                        gap="xs",
                    ),
                    href="/",
                    target="_self",
                    underline="never",
                    visibleFrom="sm",
                    **{"aria-label": "stk-draw home"},
                ),
            ],
            gap="xs",
        ),
        dmc.TextInput(
            id="graph-name-input",
            **{"aria-label": "Topology graph name"},
            placeholder="topology_graph",
            value="",
            size="lg",
            debounce=True,  # save on enter or blur
            style={"flex": 1},
        ),
        dmc.Group(
            children=[
                dmc.Tooltip(
                    dmc.Anchor(
                        dmc.ThemeIcon(
                            DashIconify(
                                icon="radix-icons:github-logo",
                                width=32,
                            ),
                            variant="transparent",
                            size="xl",
                        ),
                        href=REPO_URL,
                        target="_blank",
                        **{"aria-label": "Source code on GitHub"},
                    ),
                    label="Source code on GitHub",
                    withArrow=True,
                ),
                dmc.ColorSchemeToggle(
                    lightIcon=dmc.Tooltip(
                        DashIconify(icon="tabler:sun-high-filled", width=34),
                        label="Switch to dark mode",
                        withArrow=True,
                    ),
                    darkIcon=dmc.Tooltip(
                        DashIconify(icon="tabler:moon-filled", width=33),
                        label="Switch to light mode",
                        withArrow=True,
                    ),
                    id="color-mode-toggle",
                    variant="transparent",
                    size="xl",
                    **{"aria-label": "Switch between light and dark mode"},
                ),
            ],
            gap="xs",
        ),
    ],
    justify="space-between",
    gap="lg",
    mb="xs",
)
