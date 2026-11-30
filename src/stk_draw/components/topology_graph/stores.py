from dash import dcc, html

from settings.config import GRAPH_RADII
from settings.defaults import DEFAULT_GRAPH


graph_stores = html.Div(
    id="graph-stores",
    children=[
        # The open topology type's graph
        dcc.Store(id="graph", data=DEFAULT_GRAPH, storage_type="local"),
        # The other topology types' graphs: topology type -> graph
        dcc.Store(id="graphs", data={}, storage_type="local"),
        dcc.Store(id="graph-selected-vertices", data=None),
        dcc.Store(id="graph-selected-edges", data=None),
        dcc.Store(id="graph-select-multiple", data=False),
        dcc.Store(id="graph-drag-origin", data=None),
        dcc.Store(
            id="graph-drag-info",
            data={"dragging": False, "dx": 0, "dy": 0, "dz": 0},
        ),
        dcc.Store(id="graph-tube-radius", data=GRAPH_RADII["tube"], storage_type="local"),
        dcc.Store(id="graph-sphere-radius", data=GRAPH_RADII["sphere"], storage_type="local"),
        # Set by assets/vtk_utils.js once the view has finished mounting
        dcc.Store(id="graph-view-settled"),
    ],
)
