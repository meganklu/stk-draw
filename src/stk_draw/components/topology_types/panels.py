"""
Topology Type Panels
====================


Controls that only some topology types have. ``TYPE_PANELS`` maps a topology
type to a panel added to the topology graph menu while that type is open. A
type without one only has the shared menu. Start the ids of a panel's
components with its type (e.g., ``cage-...``) and put its callbacks in
``callbacks/topology_types/<type>.py``.
"""

from dash import html

# topology type -> panel shown in the topology graph menu for that type
TYPE_PANELS: dict = {}


type_panels = html.Div(
    [
        # Shown only while its type is open (callbacks/shell/navigation.py)
        html.Div(
            panel,
            id={"type": "graph-type-panel", "topology_type": topology_type},
            style={"display": "none"},
        )
        for topology_type, panel in TYPE_PANELS.items()
    ]
)
