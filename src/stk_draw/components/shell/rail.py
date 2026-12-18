from dash import dcc, html
import dash_mantine_components as dmc

from components.common.icons import icon_button
from components.common.tooltip import with_tooltip
from components.shell.export_modals import (
    export_images_downloads,
    export_images_modal,
    export_molecules_downloads,
    export_molecules_modal,
    export_stk_code_download,
    export_stk_code_modal,
)
from components.shell.file_modals import (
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


# Icons for the whole workspace, beside the cards on desktop and in a row
# above them on smaller screens (styles.css)
rail = dmc.Card(
    [
        with_tooltip(
            workspace_upload(
                "rail",
                icon_button("rail-open-button", "tabler:folder-open", "Open"),
            ),
            id="rail-open-tooltip",
            label=["Open ", hotkey_kbd("workspace-open")],
            position="right",
        ),
        with_tooltip(
            icon_button("rail-save-button", "tabler:device-floppy", "Save"),
            id="rail-save-tooltip",
            label=["Save ", hotkey_kbd("workspace-save")],
            position="right",
        ),
        with_tooltip(
            icon_button(
                "rail-stk-code-button",
                "tabler:code",
                "Export stk code",
            ),
            id="rail-stk-code-tooltip",
            label=["Export ", html.I("stk"), " code"],
            position="right",
        ),
        with_tooltip(
            icon_button(
                "rail-export-images-button",
                "tabler:photo",
                "Export images",
            ),
            id="rail-export-images-tooltip",
            label=["Export images ", hotkey_kbd("workspace-export-images")],
            position="right",
        ),
        with_tooltip(
            icon_button(
                "rail-export-molecules-button",
                "tabler:file-export",
                "Export molecules",
            ),
            id="rail-export-molecules-tooltip",
            label=["Export molecules ", hotkey_kbd("workspace-export-molecules")],
            position="right",
        ),
        html.Div(className="rail-divider"),
        # Icon, color and tooltip set in callbacks/shell/cameras.py
        with_tooltip(
            icon_button(
                "sync-views-button",
                "tabler:refresh-off",
                "Sync views",
                disabled=True,
            ),
            id="sync-views-tooltip",
            label="Build molecule to sync views",
            position="right",
        ),
        export_stk_code_modal,
        export_stk_code_download,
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
