"""
Interaction modes
=========


Defines interaction settings for Navigate and Manipulate.
"""

navigate_interaction = [
    {
        "button": 1,
        "action": "Rotate",
    },
    {
        "button": 2,
        "action": "Pan",
    },
    {
        "button": 3,
        "action": "Zoom",
        "scrollEnabled": True,
    },
    {
        "button": 1,
        "action": "Pan",
        "shift": True,
    },
    {
        "button": 1,
        "action": "Zoom",
        "alt": True,
    },
    {
        "button": 1,
        "action": "ZoomToMouse",
        "control": True,
    },
    {
        "button": 1,
        "action": "Roll",
        "alt": True,
        "shift": True,
    },
]

manipulate_interaction = [
    {
        "button": 3,
        "action": "Rotate",
    },
    {
        "button": 2,
        "action": "Pan",
    },
    {
        "action": "Zoom",
        "scrollEnabled": True,
    },
]
