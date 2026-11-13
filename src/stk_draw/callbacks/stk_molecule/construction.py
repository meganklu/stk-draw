"""
stk Molecule Construction Callbacks
===================================


Callbacks for building the stk molecule from the topology graph and
building blocks.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    no_update,
)
from dash.exceptions import PreventUpdate
from stk_utils.stk_dict import mol_to_dict
from stk_utils.topology_types import vertex_classes
from stk_utils.custom_topology import CustomTopology
from stk_utils.building_blocks import bbs_from_data
from components.common.notification import notify
import stk


@callback(
    Output("mol", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("optimizer", "data", allow_duplicate=True),
    Input("graph", "data"),
    Input("building-blocks", "data"),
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
