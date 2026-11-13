import dash_mantine_components as dmc

from stk_utils.topology_types import topology_type_options


graph_type_select = dmc.Select(
    id="graph-type-select",
    className="menu-select",
    label="Topology graph type",
    data=topology_type_options(),
    placeholder="Select topology graph type",
    allowDeselect=False,
    searchable=True,
)


nav_drawer = dmc.Drawer(
    title="stk-draw",
    id="nav-drawer",
    opened=False,
    keepMounted=True,
    children=dmc.Stack(
        [
            graph_type_select,
            dmc.Button(
                "Reset window layout",
                id="reset-window-layout-button",
                variant="light",
                n_clicks=0,
            ),
        ],
        gap="md",
    ),
)
