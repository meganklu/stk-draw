"""
Defaults
========


The topology graph and building blocks the app opens with.
"""

import stk

from stk_utils.stk_dict import mol_to_dict
from topology_graph.topology_graph import TopologyGraph


# stk TwoPlusFour cage
_default_graph = TopologyGraph.from_stk_code(
    "two_plus_four", "cage", stk.cage.TwoPlusFour
)
# Building blocks (DEFAULT_BBS) placed on the stk vertex ids
for _vertex_id, _bb_name in {
    0: "bb1", 1: "bb1", 2: "bb2", 4: "bb2", 3: "bb3", 5: "bb3"
}.items():
    _default_graph.get_vertex(_vertex_id).building_block = _bb_name
DEFAULT_GRAPH = _default_graph.to_dict()


_pd = stk.BuildingBlock(
    smiles="[Pd+2]",
    functional_groups=(stk.SingleAtom(stk.Pd(0, charge=2)) for i in range(4)),
    position_matrix=[[0, 0, 0]],
)

_long_ligand = stk.BuildingBlock(
    smiles="Cc3cncc(C#Cc2cccc(C#Cc1cccnc1)c2)c3",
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

# Building blocks of DEFAULT_GRAPH (assigned on its vertices above)
DEFAULT_BBS = [
    {"name": "bb1", "mol": mol_to_dict(_pd), "active": True, "source": "editor"},
    {"name": "bb2", "mol": mol_to_dict(_long_ligand), "active": True, "source": "editor"},
    {"name": "bb3", "mol": mol_to_dict(_short_ligand), "active": True, "source": "editor"},
]
