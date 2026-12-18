from dash import dcc, html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from components.common.tooltip import with_tooltip
from components.shell.modals import (
    export_images_downloads,
    export_images_modal,
    export_molecules_downloads,
    export_molecules_modal,
    open_modal,
    open_stores,
    save_download,
    save_modal,
)
from settings.hotkeys import hotkey_kbd


def workspace_upload(index, children, **kwargs):
    """``dcc.Upload`` that opens a workspace file (.json, see
    workspace/file.py) through the open modal (callbacks/shell/open.py).

    All instances share one callback via the pattern-matching id
    ``{"type": "workspace-upload", "index": index}``, so ``index`` must be
    unique per instance. ``kwargs`` go to ``dcc.Upload`` (e.g.,
    ``disable_click=True`` for a drag-and-drop area).
    """
    return dcc.Upload(
        id={"type": "workspace-upload", "index": index},
        children=children,
        accept=".json",
        **kwargs,
    )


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
            workspace_upload(
                "rail",
                rail_button("rail-open-button", "tabler:folder-open", "Open"),
            ),
            id="rail-open-tooltip",
            label=["Open ", hotkey_kbd("graph-open")],
            position="right",
        ),
        with_tooltip(
            rail_button("rail-save-button", "tabler:device-floppy", "Save"),
            id="rail-save-tooltip",
            label=["Save ", hotkey_kbd("graph-save")],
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
        save_modal,
        save_download,
        open_modal,
        open_stores,
    ],
    id="rail",
    withBorder=True,
    padding="xs",
    **{"data-status": "primary"},
)
