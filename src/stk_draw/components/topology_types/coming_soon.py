import dash_mantine_components as dmc


# Shown instead of the workspace while a topology type that can't be built
# yet. The text is set by callbacks/shell/navigation.py
coming_soon = dmc.Center(
    dmc.Stack(
        [
            dmc.Title(id="coming-soon-title", order=2),
            dmc.Text(id="coming-soon-text", c="dimmed"),
            dmc.Text(
                "Choose another topology graph type from the menu.",
                c="dimmed",
            ),
        ],
        align="center",
        gap="xs",
    ),
    id="coming-soon",
    className="coming-soon",
    style={"display": "none"},
)
