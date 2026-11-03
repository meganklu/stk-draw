"""
Empty mesh states
=========


Placeholder mesh states for views with nothing to render.
"""

# For meshes that never carry a field (e.g., edges, highlights)
EMPTY_MESH_STATE = {"mesh": {"points": []}}

# For meshes colored by a "colors" point field (e.g., atoms, bonds, vertices)
EMPTY_COLORED_MESH_STATE = {
    "mesh": {"points": []},
    "field": {
        "name": "colors",
        "values": [],
        "numberOfComponents": 3,
        "type": "Uint8Array",
        "location": "PointData",
    },
}
