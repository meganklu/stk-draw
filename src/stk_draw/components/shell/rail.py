from dash import html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from components.common.tooltip import with_tooltip
from components.shell.modals import (
    export_images_downloads,
    export_images_modal,
    export_molecules_downloads,
    export_molecules_modal,
)
from components.topology_graph.menu import graph_upload
from settings.hotkeys import hotkey_kbd


# Fits the buttons, the card's padding and its border
RAIL_WIDTH = "3rem"


def rail_icon(icon: str):
    return DashIconify(icon=icon, width=30)


def rail_button(id: str, icon: str, label: str, **kwargs):
    """Icon button on the rail. ``label`` names it for screen readers, and
    ``kwargs`` go to ``dmc.ActionIcon``."""
    return dmc.ActionIcon(
        rail_icon(icon),
        id=id,
        n_clicks=0,
        variant="subtle",
        size="lg",
        **{"aria-label": label},
        **kwargs,
    )


# Icons for the whole workspace, beside the cards on desktop and in a row
# above them on smaller screens (styles.css)
rail = dmc.Card(
    [
        with_tooltip(
            graph_upload(
                "rail",
                rail_button(
                    "rail-open-button",
                    "tabler:folder-open",
                    "Open topology graph",
                ),
            ),
            id="rail-open-tooltip",
            label=["Open topology graph ", hotkey_kbd("graph-open")],
            position="right",
        ),
        with_tooltip(
            rail_button(
                "rail-save-button",
                "tabler:device-floppy",
                "Save topology graph",
            ),
            id="rail-save-tooltip",
            label=["Save topology graph ", hotkey_kbd("graph-save")],
            position="right",
        ),
        with_tooltip(
            rail_button(
                "rail-stk-code-button",
                "tabler:code",
                "Export stk code",
            ),
            id="rail-stk-code-tooltip",
            label="Export stk code",
            position="right",
        ),
        with_tooltip(
            rail_button(
                "rail-export-images-button",
                "tabler:photo",
                "Export images",
            ),
            id="rail-export-images-tooltip",
            label="Export images",
            position="right",
        ),
        with_tooltip(
            rail_button(
                "rail-export-molecules-button",
                "tabler:file-export",
                "Export molecules",
            ),
            id="rail-export-molecules-tooltip",
            label="Export molecules",
            position="right",
        ),
        html.Div(className="rail-divider"),
        # Icon, color and tooltip set in callbacks/shell/cameras.py
        with_tooltip(
            rail_button(
                "sync-views-button",
                "tabler:refresh-off",
                "Sync views",
                disabled=True,
            ),
            id="sync-views-tooltip",
            label="Build molecule to sync views",
            position="right",
        ),
        export_images_modal,
        export_images_downloads,
        export_molecules_modal,
        export_molecules_downloads,
    ],
    id="rail",
    withBorder=True,
    padding="xs",
    **{"data-status": "primary"},
)
