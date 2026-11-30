import dash_mantine_components as dmc


def with_tooltip(
    child,
    id: str,
    label: str,
    position: str = "top",
    full_width: bool = False,
):
    """Wrap `child` in a tooltip that can also show while `child` is disabled.

    The wrapper box is ``fit-content`` by default; set ``full_width`` to make
    it fill its container (e.g., for dropdown menu items).
    """
    box_wrapper_props = {"className": "tooltip-wrapper"}
    if full_width:
        box_wrapper_props["w"] = "100%"
    return dmc.Tooltip(
        child,
        id=id,
        label=label,
        position=position,
        multiline=True,
        maw=300,
        withArrow=True,
        boxWrapperProps=box_wrapper_props,
    )
