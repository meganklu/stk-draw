"""
Topology graph types available in stk and the vertex types for each.
"""

import inspect

import stk

# topology type -> (label, stk subpackage, stk TopologyGraph base class)
TOPOLOGY_TYPES = {
    "cage": ("Cage", stk.cage, stk.cage.Cage),
    "metal_complex": (
        "Metal complex",
        stk.metal_complex,
        stk.metal_complex.MetalComplex,
    ),
    "host_guest": (
        "Host-guest complex",
        stk.host_guest,
        stk.host_guest.Complex,
    ),
    "polymer": (
        "Polymer",
        stk.polymer,
        stk.polymer.Linear,
    ),  # TODO: add helix polymer
    "cof": ("COF", stk.cof, stk.cof.Cof),
    "macrocycle": ("Macrocycle", stk.macrocycle, stk.macrocycle.Macrocycle),
    "rotaxane": ("Rotaxane", stk.rotaxane, stk.rotaxane.NRotaxane),
    "small": ("Small molecule", stk.small, stk.small.NCore),
}

DEFAULT_TOPOLOGY_TYPE = "cage"


def topology_type_options() -> list[dict]:
    """
    Get the topology types as options for a dropdown.
    """
    return [
        {"label": label, "value": topology_type}
        for topology_type, (label, _, _) in TOPOLOGY_TYPES.items()
    ]


def vertex_classes(topology_type: str) -> dict[str, type[stk.Vertex]]:
    """
    Get the stk vertex classes available for a topology type.

    Returns:
        A dictionary mapping vertex type name -> stk Vertex subclass.
    """
    _, module, _ = TOPOLOGY_TYPES[topology_type]
    return {
        name: cls
        for name, cls in inspect.getmembers(module, inspect.isclass)
        if issubclass(cls, stk.Vertex)
    }


def vertex_types(topology_type: str) -> list[str]:
    """
    Get the names of the vertex types available for a topology type.
    """
    return list(vertex_classes(topology_type))
