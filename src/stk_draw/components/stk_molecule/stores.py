from dash import dcc, html

from settings.config import MOL_RADII


mol_stores = html.Div(
    id="mol-stores",
    children=[
        dcc.Store(id="mol", data=None, storage_type="local"),
        dcc.Store(id="mol-selected-atoms", data=None),
        dcc.Store(id="mol-selected-bonds", data=None),
        # Optimization to run: {"method", "params", "notification"}
        dcc.Store(id="mol-optimizer", data=None),
        # Result of an optimization: {"id", "mol" (left out on failure),
        # "notifications"}. Applied by assets/optimization.js only if its id
        # matches the notification id of the request in mol-optimizer, so
        # results of canceled optimizations are dropped.
        dcc.Store(id="mol-optimize-result", data=None),
        # Key of the method open in the optimize modal
        dcc.Store(id="mol-optimize-method", data=None),
        # Last parameters run for each method: {method key: {name: value}}
        dcc.Store(id="mol-optimize-params", data={}, storage_type="local"),
        # Also used by the building block view
        dcc.Store(id="mol-tube-radius", data=MOL_RADII["tube"], storage_type="local"),
        dcc.Store(id="mol-sphere-radius", data=MOL_RADII["sphere"], storage_type="local"),
        dcc.Store(id="mol-show-hs", data=True, storage_type="local"),
        # Set by assets/vtk_utils.js once the view has finished mounting
        dcc.Store(id="mol-view-settled"),
    ],
)
