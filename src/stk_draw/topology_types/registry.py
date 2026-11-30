"""
Topology Type Registry
======================


The supported stk topology graph types for stk-draw.
A supported type has its own module in this package (see ``cage.py``);
the others are listed here without a molecule builder until they can be built.
"""

import stk

from topology_types.base import TopologyType
from topology_types.cage import CAGE

TOPOLOGY_TYPES: dict[str, TopologyType] = {
    topology_type.key: topology_type
    for topology_type in (
        CAGE,
        TopologyType(
            "metal_complex",
            "Metal complex",
            stk.metal_complex,
            stk.metal_complex.MetalComplex,
        ),
        TopologyType(
            "host_guest",
            "Host-guest complex",
            stk.host_guest,
            stk.host_guest.Complex,
        ),
        # TODO: add helix polymer
        TopologyType("polymer", "Polymer", stk.polymer, stk.polymer.Linear),
        TopologyType("cof", "COF", stk.cof, stk.cof.Cof),
        TopologyType(
            "macrocycle", "Macrocycle", stk.macrocycle, stk.macrocycle.Macrocycle
        ),
        TopologyType(
            "rotaxane", "Rotaxane", stk.rotaxane, stk.rotaxane.NRotaxane
        ),
        TopologyType("small", "Small molecule", stk.small, stk.small.NCore),
    )
}

DEFAULT_TOPOLOGY_TYPE = "cage"


def topology_type_path(topology_type: str) -> str:
    """
    Get the URL path of a topology type (e.g., ``"/metal-complex"``).
    """
    return "/" + topology_type.replace("_", "-")


def topology_type_from_path(path: str | None) -> str | None:
    """
    Get the topology type of a URL path, or None if it isn't a type's path.
    """
    topology_type = (path or "").strip("/").replace("-", "_")
    return topology_type if topology_type in TOPOLOGY_TYPES else None


def topology_type_options() -> list[dict]:
    """
    Get the topology types as options for a dropdown.
    """
    return [
        {"label": topology_type.label, "value": key}
        for key, topology_type in TOPOLOGY_TYPES.items()
    ]
