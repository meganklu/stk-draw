"""Cards shared by the modals."""

from dash import html
import dash_mantine_components as dmc


def part_card(checkbox, children=None, right=None, **kwargs):
    """Card for one part a modal can open, save or export, headed by its
    ``checkbox``. Its border is the primary color while any checkbox in it is
    checked (``.part-card`` in styles.css).

    Args:
        checkbox: The part's ``dmc.Checkbox``.
        children: Below the checkbox, one per row, e.g. a checkbox per
            building block, then the part's options.
        right: Beside the checkbox, e.g. an option for the whole part. When
            the card is too narrow for both, it moves below the first child.
        kwargs: Go to ``dmc.Card`` (e.g., ``id`` and ``style`` to hide it).
    """
    if children is None:
        children = []
    elif not isinstance(children, list):
        children = [children]
    items = [html.Div(checkbox, className="part-card-checkbox")]
    if right is not None:
        items.append(html.Div(right, className="part-card-right"))
    return dmc.Card(
        html.Div(items + children, className="part-card-grid"),
        withBorder=True,
        padding="sm",
        className="part-card",
        **kwargs,
    )


def part_cards(cards):
    """The part cards of a modal, spaced like the rest of its content."""
    return dmc.Stack(cards, gap="sm", mt="xs")


def bbs_card(prefix: str, **kwargs):
    """Card with a checkbox for every building block ("<prefix>-bbs-checkbox",
    checked when every building block is and indeterminate when only some
    are) and one for each ("<prefix>-bbs", filled into
    "<prefix>-bb-checkboxes")."""
    return part_card(
        dmc.Checkbox(id=f"{prefix}-bbs-checkbox", label="Building blocks"),
        dmc.CheckboxGroup(
            dmc.Stack(id=f"{prefix}-bb-checkboxes", gap="sm"),
            id=f"{prefix}-bbs",
            value=[],
            pl="xl",
            **{"aria-label": "Building blocks"},
        ),
        **kwargs,
    )
