"""
Demo zirconium cluster topology graph.
=========


Generate a topology graph and export as a dictionary.
"""

from topology_gui._internal.topology_graph.topology_graph import TopologyGraph

import numpy as np


def initial_graph_dict() -> dict:
    # TopologyGraph initialization
    initial_graph = TopologyGraph("zr_cluster")

    a = 1  # a1y
    b = 0.5  # b
    c = 1  # c
    dy = -2  # d1y
    dz = 1  # d1z

    initial_graph.add_vertex([0, a, 0], "MetalVertex", [255, 0, 0])
    initial_graph.add_vertex(
        [a * np.sqrt(3) / 2, -1 * a / 2, 0], "MetalVertex", [255, 0, 0]
    )
    initial_graph.add_vertex(
        [-1 * a * np.sqrt(3) / 2, -1 * a / 2, 0], "MetalVertex", [255, 0, 0]
    )
    initial_graph.add_vertex([0, 0, b], "UnaligningVertex", [255, 255, 0])
    initial_graph.add_vertex([0, a + c, 0], "CpLigandVertex", [0, 255, 0])
    initial_graph.add_vertex(
        [(a + c) * np.sqrt(3) / 2, -1 * (a + c) / 2, 0],
        "CpLigandVertex",
        [0, 255, 0],
    )
    initial_graph.add_vertex(
        [-1 * (a + c) * np.sqrt(3) / 2, -1 * (a + c) / 2, 0],
        "CpLigandVertex",
        [0, 255, 0],
    )
    initial_graph.add_vertex([0, dy, dz], "BiDentateLigandVertex", [0, 0, 255])
    initial_graph.add_vertex(
        [dy * np.sqrt(3) / 2, -1 * dy / 2, dz],
        "BiDentateLigandVertex",
        [0, 0, 255],
    )
    initial_graph.add_vertex(
        [-1 * dy * np.sqrt(3) / 2, -1 * dy / 2, dz],
        "BiDentateLigandVertex",
        [0, 0, 255],
    )
    initial_graph.add_vertex(
        [0, dy, -1 * b], "BiDentateLigandVertex", [255, 0, 255]
    )
    initial_graph.add_vertex(
        [dy * np.sqrt(3) / 2, -1 * dy / 2, -1 * b],
        "BiDentateLigandVertex",
        [255, 0, 255],
    )
    initial_graph.add_vertex(
        [-1 * dy * np.sqrt(3) / 2, -1 * dy / 2, -1 * b],
        "BiDentateLigandVertex",
        [255, 0, 255],
    )

    # Zr-Zr
    initial_graph.add_edge(0, 1)
    initial_graph.add_edge(0, 2)
    initial_graph.add_edge(1, 2)
    # Zr-O (center)
    initial_graph.add_edge(0, 3)
    initial_graph.add_edge(1, 3)
    initial_graph.add_edge(2, 3)
    # Zr-Cp
    initial_graph.add_edge(0, 4)
    initial_graph.add_edge(0, 4)
    initial_graph.add_edge(0, 4)
    initial_graph.add_edge(0, 4)
    initial_graph.add_edge(0, 4)
    initial_graph.add_edge(1, 5)
    initial_graph.add_edge(1, 5)
    initial_graph.add_edge(1, 5)
    initial_graph.add_edge(1, 5)
    initial_graph.add_edge(1, 5)
    initial_graph.add_edge(2, 6)
    initial_graph.add_edge(2, 6)
    initial_graph.add_edge(2, 6)
    initial_graph.add_edge(2, 6)
    initial_graph.add_edge(2, 6)
    # Zr-O (above, blue)
    initial_graph.add_edge(0, 8)
    initial_graph.add_edge(0, 9)
    initial_graph.add_edge(1, 7)
    initial_graph.add_edge(1, 9)
    initial_graph.add_edge(2, 7)
    initial_graph.add_edge(2, 8)
    # Zr-O (below, pink)
    initial_graph.add_edge(0, 11)
    initial_graph.add_edge(0, 12)
    initial_graph.add_edge(1, 10)
    initial_graph.add_edge(1, 12)
    initial_graph.add_edge(2, 10)
    initial_graph.add_edge(2, 11)

    return initial_graph.to_dict()
