"""
Hotkeys
=======


The app's keyboard shortcuts. The browser binds them from this
table (assets/hotkeys.js, through the "hotkeys" store), and the menus show
their labels, made from ``keys`` for Mac and for Windows/Linux, with
``hotkey_kbd``.

Each hotkey has:

- ``keys``: hotkeys-js key names, with a ``ctrl`` and a ``cmd`` version of
  shortcuts so they work on every platform.
- ``scope``: where it works. "workspace" hotkeys only work while the
  workspace is shown and no modal, drawer or popover is open, and "graph"
  hotkeys only while the topology graph card is shown too (not collapsed).
- ``button`` (optional): id of the button the hotkey clicks. Hotkeys without
  one have a handler of the same name in assets/hotkeys.js.
"""

import dash_mantine_components as dmc
from dash import html

HOTKEYS = {
    # Workspace file
    # Handled in assets/hotkeys.js, which clicks the rail's open upload's file input
    "workspace-open": {
        "keys": "ctrl+o,cmd+o",
        "scope": "workspace",
    },
    "workspace-save": {
        "keys": "ctrl+s,cmd+s",
        "scope": "workspace",
        "button": "rail-save-button",
    },
    # Export
    "workspace-export-molecules": {
        "keys": "ctrl+e,cmd+e",
        "scope": "workspace",
        "button": "rail-export-molecules-button",
    },
    "workspace-export-images": {
        "keys": "ctrl+shift+e,shift+cmd+e",
        "scope": "workspace",
        "button": "rail-export-images-button",
    },
    # New graph
    "graph-new": {
        "keys": "ctrl+g,cmd+g",
        "scope": "graph",
        "button": "graph-new-button",
    },
    "graph-stk-graph-modal": {
        "keys": "ctrl+shift+g,shift+cmd+g",
        "scope": "graph",
        "button": "graph-stk-graph-modal-button",
    },
    # Selection
    "graph-select-all": {
        "keys": "ctrl+a,cmd+a",
        "scope": "graph",
        "button": "graph-select-all-button",
    },
    "graph-deselect": {
        "keys": "ctrl+shift+a,shift+cmd+a",
        "scope": "graph",
        "button": "graph-deselect-button",
    },
    # Held down to select multiple vertices/edges
    "graph-select-multiple": {
        "keys": "shift",
        "scope": "graph",
    },
    # Editing
    "graph-navigate-mode": {
        "keys": "ctrl+1,cmd+1",
        "scope": "graph",
    },
    "graph-manipulate-mode": {
        "keys": "ctrl+2,cmd+2",
        "scope": "graph",
    },
    "graph-delete": {
        "keys": "backspace,delete",
        "scope": "graph",
        "button": "graph-delete-button",
    },
}


# How each key is shown on Mac and on Windows/Linux. Other keys are shown in
# uppercase (e.g., "a" -> "A").
KEY_LABELS = {
    "cmd": ("⌘", "Cmd"),
    "ctrl": ("⌃", "Ctrl"),
    "alt": ("⌥", "Alt"),
    "shift": ("⇧", "Shift"),
    "backspace": ("⌫", "Backspace"),
    "delete": ("⌦", "Delete"),
}


def _combo_label(combo: str, mac: bool) -> str:
    """Label for one key combination, e.g. "cmd+s" -> "⌘S" on Mac."""
    names = [
        KEY_LABELS[key][0 if mac else 1] if key in KEY_LABELS else key.upper()
        for key in combo.split("+")
    ]
    # Mac shows the keys together (e.g., "⌘S"), others joined with "+" (e.g., "Ctrl+S")
    return "".join(names) if mac else "+".join(names)


def hotkey_labels(name: str) -> tuple[str, str]:
    """A hotkey's (Mac, Windows/Linux) labels, made from its ``keys``.

    Mac uses the ``cmd`` combination and others the ``ctrl`` one, when the
    hotkey has them, and both otherwise use the first combination.
    """
    combos = [combo.strip() for combo in HOTKEYS[name]["keys"].split(",")]
    mac = next((c for c in combos if "cmd" in c.split("+")), combos[0])
    other = next((c for c in combos if "ctrl" in c.split("+")), combos[0])
    return _combo_label(mac, mac=True), _combo_label(other, mac=False)


def hotkey_kbd(name: str):
    """``dmc.Kbd`` showing a hotkey, e.g. for a menu item's ``rightSection``.

    Holds both labels, and styles.css shows the one for the viewer's OS
    from the class assets/hotkeys.js sets on ``<html>``.
    """
    mac, other = hotkey_labels(name)
    return dmc.Kbd(
        [
            html.Span(mac, className="kbd-mac"),
            html.Span(other, className="kbd-other"),
        ],
        className="menu-kbd",
    )
