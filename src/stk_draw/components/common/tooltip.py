import dash_mantine_components as dmc


def with_tooltip(child, id: str, label: str):
    """Wrap `child` in a tooltip that can also show while `child` is disabled."""
    return dmc.Tooltip(
        child,
        id=id,
        label=label,
        multiline=True,
        maw=300,
        withArrow=True,
        boxWrapperProps={"className": "tooltip-wrapper"},
    )
