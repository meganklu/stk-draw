"""
stk Molecule Callbacks
======================


Callbacks for building, rendering and exporting the stk molecule.

Sections:
    - Construction
    - Optimization
    - Selection (disabled)
    - Hover
    - Rendering
    - Export
"""

from dash import (
    callback,
    clientside_callback,
    Input,
    Output,
    State,
    ctx,
    no_update,
    ClientsideFunction,
)
from dash.exceptions import PreventUpdate

from utils.graph_selection import (
    closest_vertex,
    closest_edge,
)
from stk_utils.stk_dict import mol_to_dict, mol_from_dict
from stk_utils.topology_types import vertex_classes
from stk_utils.custom_topology import CustomTopology
from stk_utils.building_blocks import bbs_from_data
from mesh_states.stk_molecule import (
    atoms_mesh_state,
    bonds_mesh_state,
)
from mesh_states.selection import (
    highlight_spheres_mesh_state,
    highlight_tubes_mesh_state,
)
from mesh_states.empty import EMPTY_COLORED_MESH_STATE
from components.notification import notify
import stk
import stko
import numpy as np
import time


# Construction
@callback(
    Output("mol", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("optimizer", "data", allow_duplicate=True),
    Input("graph", "data"),
    Input("mol-building-blocks", "data"),
    Input("optimizer", "data"),
    State("drag-info", "data"),
    prevent_initial_call=True,
)
def graph_to_mol(graph_data, bb_data, optimizer, drag):
    if drag and drag["dragging"]:
        raise PreventUpdate  # only rebuild after vertex dragging is complete

    try:
        building_blocks = bbs_from_data(bb_data)
    except ValueError as e:
        return None, notify(str(e), "danger"), no_update

    if not graph_data["type"]:
        return (
            None,
            notify("Select a topology graph type", "danger"),
            no_update,
        )
    if not graph_data["vertices"]:
        return None, notify("Add vertices to the graph", "warning"), no_update

    vertex_mapping = vertex_classes(graph_data["type"])
    try:
        vertex_prototypes = [
            vertex_mapping[k["type"]](
                id=k["id"],
                position=k["position"],
                use_neighbor_placement=False,
                aligner_edge=0,
            )
            for k in graph_data["vertices"]
        ]
    except KeyError:
        return (
            None,
            notify(
                f"Change vertex types for graph type {graph_data['type']}",
                "danger",
            ),
            no_update,
        )
    id_mapping: dict[int, stk.Vertex] = {
        i.get_id(): i for i in vertex_prototypes
    }

    edge_prototypes = []
    for edge in graph_data["edges"]:
        for _ in range(edge["num_connections"]):
            edge_prototypes.append(
                stk.Edge(
                    id=len(edge_prototypes),
                    vertex1=id_mapping[edge["vertex1_id"]],
                    vertex2=id_mapping[edge["vertex2_id"]],
                    periodicity=(0, 0, 0),
                    position=None,
                )
            )

    stk_optimizer = stk.NullOptimizer()
    notification = no_update
    if optimizer == "collapser":
        stk_optimizer = stk.Collapser()
        notification = notify("Molecule optimized with Collapser", "success")
    elif optimizer == "mchammer":
        stk_optimizer = stk.MCHammer()
        notification = notify("Molecule optimized with MCHammer", "success")

    try:
        mol = stk.ConstructedMolecule(
            topology_graph=CustomTopology(
                topology_type="cage",
                building_blocks=building_blocks,
                vertex_prototypes=vertex_prototypes,
                edge_prototypes=edge_prototypes,
                # vertex_alignments=vertex_alignments,
                # vertex_positions=vertex_positions,
                reaction_factory=stk.DativeReactionFactory(
                    stk.GenericReactionFactory(
                        bond_orders={
                            frozenset(
                                {
                                    stk.GenericFunctionalGroup,
                                    stk.SingleAtom,
                                }
                            ): 9,
                        },
                    ),
                ),
                # num_processes: int = 1,
                # optimizer: stk.Optimizer = stk.NullOptimizer(),  # noqa: B008
                # scale_multiplier: float = 1.0,
                optimizer=stk_optimizer,
            ),
        )
    except Exception as e:
        return (
            None,
            notify(
                f"Unable to build stk molecule: {type(e).__name__}: {e}",
                "danger",
            ),
            no_update,
        )

    return mol_to_dict(mol), notification, None


# Optimization
@callback(
    Output("optimize-dropdown", "disabled"),
    Output("optimize-dropdown-button", "disabled"),
    Input("mol", "data")
)
def enable_optimize(mol_data):
    if mol_data:
        return False, False
    return True, True


@callback(
    Output("optimize-tooltip", "disabled"),
    Input("optimize-dropdown", "disabled"),
)
def enable_optimize_tooltip(disabled):
    return not disabled


@callback(
    Output("optimizer", "data", allow_duplicate=True),
    Input("collapser-button", "n_clicks"),
    prevent_initial_call=True,
)
def set_optimizer_collapser(n_clicks):
    return "collapser"


@callback(
    Output("optimizer", "data", allow_duplicate=True),
    Input("mchammer-button", "n_clicks"),
    prevent_initial_call=True,
)
def set_optimizer_mchammer(n_clicks):
    return "mchammer"


@callback(
    Output("mol", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("gfnff-button", "n_clicks"),
    State("mol", "data"),
    prevent_initial_call=True,
)
def gfnff_optimization(n_clicks, mol_data):
    mol = mol_from_dict(mol_data)
    gfnff = stko.OptimizerSequence(
        stko.GFNFFTopo(
            version="harmonic2020",
            charge=6,  # TODO: check optimization parameters
            solvent="dmso",
            square_planar=True,
        ),
        stko.GFNFFTopo(
            version="conformer2020",
            charge=6,
            solvent="dmso",
            square_planar=True,
        ),
    )
    mol_optimized = gfnff.optimize(mol)
    if mol_optimized:
        return mol_to_dict(mol_optimized), notify(
            "Molecule optimized with GFN-FF", "success"
        )


# Selection
# @callback(
#     Output("selected-atoms", "data", allow_duplicate=True),
#     Output("selected-bonds", "data", allow_duplicate=True),
#     Output("notifications", "sendNotifications", allow_duplicate=True),
#     Input("stk-molecule-view", "clickInfo"),
#     State("select-multiple", "children"),
#     State("mol", "data"),
#     State("selected-atoms", "data"),
#     State("selected-bonds", "data"),
#     prevent_initial_call=True,
# )
# def select_mol(info, select_multiple, mol_data, selected_atoms, selected_bonds):
#     if not info or "representationId" not in info:
#         raise PreventUpdate
#
#     multiple = select_multiple == "Disable select multiple"
#     # Selecting multiple keeps the selection of the other kind of object
#     other = no_update if multiple else None
#
#     point = np.array(info["worldPosition"])
#     mol = mol_from_dict(mol_data)
#     atoms = {atom.get_id(): atom for atom in mol.get_atoms()}
#     atom_ids = np.array(list(atoms.keys()))
#     atom_positions = mol.get_position_matrix()
#
#     if info["representationId"] in ("atoms-rep", "highlight-atom-rep"):
#         # Select index of the atom closest to the mouse click position
#         atom_id = int(closest_vertex(point, atom_ids, atom_positions))
#         atom = atoms[atom_id]
#         x, y, z = atom_positions[atom_id]
#         if selected_atoms is not None and atom_id in selected_atoms:
#             # Deselect
#             selected_atoms.remove(atom_id)
#             return selected_atoms or None, other, no_update
#         return (
#             (selected_atoms or []) + [atom_id] if multiple else [atom_id],
#             other,
#             notify(
#                 f"Atom {atom_id}: {atom.__class__.__name__} at ({x:.2f}, {y:.2f}, {z:.2f})",
#                 "info",
#             ),
#         )
#
#     if info["representationId"] in ("bonds-rep", "highlight-bond-rep"):
#         bonds = {}
#         for bond in mol.get_bonds():
#             atom1 = bond.get_atom1().get_id()
#             atom2 = bond.get_atom2().get_id()
#             bonds[(atom1, atom2)] = bond
#         bond_atom_ids = np.array(list(bonds.keys()))
#
#         (atom1_id, atom2_id) = closest_edge(
#             point, atom_ids, atom_positions, bond_atom_ids
#         )
#         atom1_id, atom2_id = sorted((int(atom1_id), int(atom2_id)))
#         selected_bond = [atom1_id, atom2_id]
#         if selected_bonds is not None and selected_bond in selected_bonds:
#             # Deselect
#             selected_bonds.remove(selected_bond)
#             return other, selected_bonds or None, no_update
#         bond = bonds.get((atom1_id, atom2_id)) or bonds.get(
#             (atom2_id, atom1_id)
#         )
#         element1 = atoms[atom1_id].__class__.__name__
#         element2 = atoms[atom2_id].__class__.__name__
#         order = bond.get_order() if bond is not None else "?"
#         return (
#             other,
#             (selected_bonds or []) + [selected_bond]
#             if multiple
#             else [selected_bond],
#             notify(
#                 f"Bond between atom {atom1_id} ({element1}) and atom {atom2_id} ({element2}) with order {order}",
#                 "info",
#             ),
#         )
#
#     raise PreventUpdate


# Hover
@callback(
    Output("stk-molecule-tooltip", "label"),
    Output("stk-molecule-tooltip", "disabled"),
    Input("stk-molecule-view", "hoverInfo"),
    State("mol", "data"),
    prevent_initial_call=True,
)
def hover_mol(info, mol_data):
    if not info or "representationId" not in info:
        return "", True

    point = np.array(info["worldPosition"])
    mol = mol_from_dict(mol_data)
    atoms = {atom.get_id(): atom for atom in mol.get_atoms()}
    atom_ids = np.array(list(atoms.keys()))
    atom_positions = mol.get_position_matrix()

    if info["representationId"] in ("atoms-rep", "highlight-atom-rep"):
        # Select index of the atom closest to the mouse click position
        atom_id = int(closest_vertex(point, atom_ids, atom_positions))
        atom = atoms[atom_id]
        x, y, z = atom_positions[atom_id]
        return (
            f"Atom {atom_id}: {atom.__class__.__name__} at ({x:.2f}, {y:.2f}, {z:.2f})",
            False
        )

    if info["representationId"] in ("bonds-rep", "highlight-bond-rep"):
        bonds = {}
        for bond in mol.get_bonds():
            atom1 = bond.get_atom1().get_id()
            atom2 = bond.get_atom2().get_id()
            bonds[(atom1, atom2)] = bond
        bond_atom_ids = np.array(list(bonds.keys()))

        (atom1_id, atom2_id) = closest_edge(
            point, atom_ids, atom_positions, bond_atom_ids
        )
        atom1_id, atom2_id = sorted((int(atom1_id), int(atom2_id)))
        bond = bonds.get((atom1_id, atom2_id)) or bonds.get(
            (atom2_id, atom1_id)
        )
        element1 = atoms[atom1_id].__class__.__name__
        element2 = atoms[atom2_id].__class__.__name__
        order = bond.get_order() if bond is not None else "?"
        return (
            f"Bond between atom {atom1_id} ({element1}) and atom {atom2_id} ({element2}) with order {order}",
            False
        )

    return "", True


# Rendering
@callback(
    Output("bonds-mesh", "state"),
    Output("atoms-mesh", "state"),
    Output("stk-molecule-view", "triggerResetCamera"),
    Output("stk-molecule-loading-overlay", "visible"),
    Input("mol", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
    Input("color-mode-switch", "checked"),
    Input("stk-molecule-view-settled", "data"),
)
def render_mol(mol_data, tube_radius, sphere_radius, color_mode_switch, vtk_settled):
    # Keep the camera when only the atom colors change
    reset = no_update if ctx.triggered_id == "color-mode-switch" else time.time()
    if mol_data:
        mol = mol_from_dict(mol_data)
        return (
            bonds_mesh_state(mol, sphere_radius * 3, tube_radius * 3, color_mode_switch),
            atoms_mesh_state(mol, sphere_radius * 3, color_mode_switch),
            reset,
            False,
        )
    return EMPTY_COLORED_MESH_STATE, EMPTY_COLORED_MESH_STATE, reset, False


@callback(
    Output("highlight-atom-mesh", "state"),
    Output("highlight-atom-rep", "actor"),
    Input("selected-atoms", "data"),
    Input("sphere-radius", "data"),
    Input("mol", "data"),
)
def render_selected_atoms(selected_atoms, sphere_radius, mol_data):
    if selected_atoms is None or mol_data is None:
        return no_update, {"visibility": False}
    mol = mol_from_dict(mol_data)
    all_positions = mol.get_position_matrix()
    positions = []
    for id in selected_atoms:
        positions.append(all_positions[id])
    return highlight_spheres_mesh_state(positions, sphere_radius * 3), {
        "visibility": True
    }


@callback(
    Output("highlight-bond-mesh", "state"),
    Output("highlight-bond-rep", "actor"),
    Input("selected-bonds", "data"),
    Input("tube-radius", "data"),
    Input("mol", "data"),
)
def render_selected_bonds(selected_bonds, tube_radius, mol_data):
    if selected_bonds is None or mol_data is None:
        return no_update, {"visibility": False}
    mol = mol_from_dict(mol_data)
    positions = mol.get_position_matrix()
    return (
        highlight_tubes_mesh_state(
            [(positions[atom1], positions[atom2]) for atom1, atom2 in selected_bonds],
            tube_radius * 3,
        ),
        {"visibility": True},
    )


@callback(
     Output("stk-molecule-card", "data-status"),
     Input("bonds-mesh", "state"),
     Input("atoms-mesh", "state"),
)
def set_mol_card_color(bonds_mesh_state, atoms_mesh_state):
    if bonds_mesh_state == EMPTY_COLORED_MESH_STATE and atoms_mesh_state == EMPTY_COLORED_MESH_STATE:
        return "danger"
    return "primary"


# Export
@callback(
    Output("to-mol-button", "disabled"),
    Output("to-xyz-button", "disabled"),
    Output("to-pdb-button", "disabled"),
    Output("mol-to-png-button", "disabled"),
    Input("mol", "data"),
)
def enable_export_mol(mol_data):
    if mol_data:
        return False, False, False, False
    return True, True, True, True


@callback(
    Output("download-mol", "data", allow_duplicate=True),
    Input("to-mol-button", "n_clicks"),
    State("mol", "data"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def export_mol(n_clicks, mol_data, graph_data):
    mol = mol_from_dict(mol_data)
    writer = stk.MolWriter()
    return dict(
        content=writer.to_string(mol),
        filename=f"{graph_data['name']}_molecule.mol",
    )


@callback(
    Output("download-mol", "data", allow_duplicate=True),
    Input("to-xyz-button", "n_clicks"),
    State("mol", "data"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def export_xyz(n_clicks, mol_data, graph_data):
    mol = mol_from_dict(mol_data)
    writer = stk.XyzWriter()
    return dict(
        content=writer.to_string(mol),
        filename=f"{graph_data['name']}_molecule.xyz",
    )


@callback(
    Output("download-mol", "data", allow_duplicate=True),
    Input("to-pdb-button", "n_clicks"),
    State("mol", "data"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def export_pdb(n_clicks, mol_data, graph_data):
    mol = mol_from_dict(mol_data)
    writer = stk.PdbWriter()
    return dict(
        content=writer.to_string(mol),
        filename=f"{graph_data['name']}_molecule.pdb",
    )


@callback(
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("download-mol", "data"),
    prevent_initial_call=True,
)
def export_mol_message(export_data):
    return notify(
        f"Exported stk molecule to file {export_data['filename']}",
        "success",
    )


clientside_callback(
    ClientsideFunction(namespace="export", function_name="export_graphics"),
    Input("mol-to-png-button", "n_clicks"),
    State("stk-molecule-view", "id"),
    State("graph", "data"),
    prevent_initial_call=True,
)
