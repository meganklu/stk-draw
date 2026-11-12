import dash_mantine_components as dmc
from dash_iconify import DashIconify

selection_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Selection",
                variant="subtle",
                rightSection=DashIconify(icon="radix-icons:chevron-down"),
            )
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem(
                    "Select all",
                    id="select-all-button",
                    n_clicks=0,
                    rightSection=dmc.Kbd("⌘ + A"),
                ),
                dmc.MenuDivider(),
                dmc.MenuItem(
                    "Enable select multiple",
                    id="enable-select-multiple-button",
                    n_clicks=0,
                    disabled=False,
                    rightSection=dmc.Kbd("shift"),
                ),
                dmc.MenuItem(
                    "Disable select multiple",
                    id="disable-select-multiple-button",
                    n_clicks=0,
                    disabled=True,
                ),
                dmc.MenuDivider(),
                dmc.MenuItem(
                    "Deselect",
                    id="deselect-button",
                    n_clicks=0,
                    disabled=True,
                ),
            ],
        ),
    ],
    keepMounted=True,
)
