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
        dmc.Switch(
            id="color-mode-switch",
            checked=True,
            persistence=True,
            withThumbIndicator=False,
            offLabel=DashIconify(icon="radix-icons:moon", width=20),
            onLabel=DashIconify(icon="radix-icons:sun", width=20),
            size="lg",
        ),
    ],
    justify="space-between",
    gap="xl",
    mb="xs",
)
