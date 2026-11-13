"""
Defaults
========


The topology graph and building blocks the app opens with.
"""

import stk

from stk_utils.stk_dict import mol_to_dict
from topology_graph.topology_graph import TopologyGraph


# stk TwoPlusFour cage
DEFAULT_GRAPH = TopologyGraph.from_stk_code(
    "two_plus_four", "cage", stk.cage.TwoPlusFour
).to_dict()


_pd = stk.BuildingBlock(
    smiles="[Pd+2]",
    functional_groups=(stk.SingleAtom(stk.Pd(0, charge=2)) for i in range(4)),
    position_matrix=[[0, 0, 0]],
)

_long_ligand = stk.BuildingBlock(
    smiles="N1=CC=CC(C#CC2=CC=CC(C#CC3=CC=CN=C3)=C2)=C1",
    functional_groups=[
        stk.SmartsFunctionalGroupFactory(
            smarts="[#6]~[#7X2]~[#6]",
            bonders=(1,),
            deleters=(),
        ),
    ],
)

_short_ligand = stk.BuildingBlock(
    smiles="N1=CC=CC(C#CC2=CN=CC=C2)=C1",
    functional_groups=[
        stk.SmartsFunctionalGroupFactory(
            smarts="[#6]~[#7X2]~[#6]",
            bonders=(1,),
            deleters=(),
        ),
    ],
)

# Placed on the vertices of DEFAULT_GRAPH
DEFAULT_BBS = [
    {"name": "bb1", "mol": mol_to_dict(_pd), "vertices": (0, 1)},
    {"name": "bb2", "mol": mol_to_dict(_long_ligand), "vertices": (2, 4)},
    {"name": "bb3", "mol": mol_to_dict(_short_ligand), "vertices": (3, 5)},
]
