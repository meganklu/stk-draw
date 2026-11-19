"""
Hotkeys
=======


The app's keyboard shortcuts. The browser binds them from this
table (assets/hotkeys.js, through the "hotkeys" store), and the menus show
their labels with ``hotkey_kbd``.

Each hotkey has:

- ``keys``: hotkeys-js key names, with a ``ctrl`` and a ``cmd`` version of
  shortcuts so they work on every platform.
- ``label``: what the menus show.
- ``scope``: where it works. "graph" hotkeys only work while the workspace is
  shown and no modal, drawer or popover is open.
- ``button`` (optional): id of the button the hotkey clicks. Hotkeys without
  one have a handler of the same name in assets/hotkeys.js.
"""

import dash_mantine_components as dmc

HOTKEYS = {
    # File
    "save-graph": {
        "keys": "ctrl+s,cmd+s",
        "scope": "graph",
        "button": "graph-save-button",
    },
    # Selection
    "select-all": {
        "keys": "ctrl+a,cmd+a",
        "label": "⌘ + A",
        "scope": "graph",
        "button": "graph-select-all-button",
    },
    "deselect": {
        "keys": "ctrl+d,cmd+d",
        "label": "⌘ + D",
        "scope": "graph",
        "button": "graph-deselect-button",
    },
    # Held down to select multiple vertices/edges
    "select-multiple": {
        "keys": "shift",
        "label": "shift",
        "scope": "graph",
    },
    # Editing
    "delete": {
        "keys": "backspace,delete",
        "label": "⌫",
        "scope": "graph",
        "button": "graph-delete-button",
    },
}


def hotkey_kbd(name: str):
    """``dmc.Kbd`` showing a hotkey, e.g. for a menu item's ``rightSection``."""
    return dmc.Kbd(HOTKEYS[name]["label"])
