from pathlib import Path

import dash_mantine_components as dmc
from markdown2dash import Divider, create_parser


TERMS_PATH = "/terms"

directives = [Divider()]
parse = create_parser(directives)

content = Path(__file__).with_name("terms.md").read_text(encoding="utf-8")


# The page at TERMS_PATH, written in terms.md. Shown and hidden by
# callbacks/shell/navigation.py
terms_page = dmc.Container(
    dmc.Stack(parse(content), gap="sm"),
    id="terms-page",
    fluid=True,
    py="md",
    style={"display": "none"},
)
