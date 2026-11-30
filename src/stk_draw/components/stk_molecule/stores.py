from dash import dcc, html

from settings.config import MOL_RADII


mol_stores = html.Div(
    id="mol-stores",
    children=[
        dcc.Store(id="mol", data=None, storage_type="local"),
        dcc.Store(id="mol-selected-atoms", data=None),
        dcc.Store(id="mol-selected-bonds", data=None),
        dcc.Store(id="mol-optimizer", data=None),
        # Also used by the building block view
        dcc.Store(id="mol-tube-radius", data=MOL_RADII["tube"], storage_type="local"),
        dcc.Store(id="mol-sphere-radius", data=MOL_RADII["sphere"], storage_type="local"),
        # Set by assets/vtk_utils.js once the view has finished mounting
        dcc.Store(id="mol-view-settled"),
    ],
)
