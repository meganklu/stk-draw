from importlib.metadata import version

from dash import html
import dash_mantine_components as dmc
from components.pages.terms import TERMS_PATH
from settings.links import AUTHORS, GROUP_URL, REPO_URL
from importlib.metadata import PackageNotFoundError


# The version set in pyproject.toml
try:
    VERSION = version("stk-draw")
except PackageNotFoundError:
    VERSION = "dev"

# Same height as the h1 logo title
LOGO_HEIGHT = "calc(var(--mantine-h1-font-size) * var(--mantine-h1-line-height))"


def external_link(text, href):
    """Text link that opens in a new tab."""
    return dmc.Anchor(text, href=href, target="_blank", underline="hover")


def wrapping_group(children, gap, **kwargs):
    """Row with `gap` between items side by side, none between wrapped lines."""
    return dmc.Group(children, gap=gap, style={"rowGap": 0}, **kwargs)


logos = wrapping_group(
    [
        dmc.Anchor(
            children=dmc.Group(
                [
                    # SVG used as a CSS mask so its color changes with color mode
                    # (an <img> can't inherit currentcolor from the page)
                    # The link's label names it
                    html.Div(
                        className="trg-svg",
                        style={"height": LOGO_HEIGHT},
                        **{"aria-hidden": "true"},
                    ),
                ],
                gap="xs",
            ),
            href=GROUP_URL,
            target="_blank",
            underline="never",
            **{"aria-label": "Tarzia Research Group"},
        ),
        dmc.Anchor(
            children=dmc.Group(
                [
                    dmc.Image(
                        src="/assets/stk-draw.svg",
                        h=LOGO_HEIGHT,
                        alt="",
                    ),
                ],
                gap="xs",
            ),
            href="/",
            target="_self",
            underline="never",
            **{"aria-label": "stk-draw home"},
        ),
    ],
    gap="xl",
    mb="xs",
)

credit_text = wrapping_group(
    [
        dmc.Text(
            [
                "Copyright © 2026 ",
                external_link(*AUTHORS[0]),
                " and ",
                external_link(*AUTHORS[1]),
            ],
            c="dimmed",
        ),
        dmc.Text(f"Version {VERSION}", c="dimmed"),
    ],
    gap="xl",
)

links = wrapping_group(
    [
        external_link("Source code", REPO_URL),
        # same tab, without reloading, so the workspace keeps its state
        dmc.Anchor("Terms of Use", href=TERMS_PATH, underline="hover"),
    ],
    gap="xl",
)

footer = html.Div(
    [
        logos,
        dmc.Group([credit_text, links], justify="space-between", gap="xs"),
    ]
)
