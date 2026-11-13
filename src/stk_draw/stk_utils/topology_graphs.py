import stk

TOPOLOGY_GRAPHS = {
    "cage": {
        "OnePlusOne": stk.cage.OnePlusOne,
        "TwoPlusTwo": stk.cage.TwoPlusTwo,
        "TwoPlusThree": stk.cage.TwoPlusThree,
        "TwoPlusFour": stk.cage.TwoPlusFour,
        "ThreePlusSix": stk.cage.ThreePlusSix,
        "FourPlusFour": stk.cage.FourPlusFour,
        "FourPlusSix": stk.cage.FourPlusSix,
        "FourPlusSix2": stk.cage.FourPlusSix2,
        "FourPlusEight": stk.cage.FourPlusEight,
        "FivePlusTen": stk.cage.FivePlusTen,
        "SixPlusEight": stk.cage.SixPlusEight,
        "SixPlusNine": stk.cage.SixPlusNine,
        "SixPlusTwelve": stk.cage.SixPlusTwelve,
        "EightPlusTwelve": stk.cage.EightPlusTwelve,
        "EightPlusSixteen": stk.cage.EightPlusSixteen,
        "TenPlusTwenty": stk.cage.TenPlusTwenty,
        "TwelvePlusThirty": stk.cage.TwelvePlusThirty,
        "TwentyPlusThirty": stk.cage.TwentyPlusThirty,
        "M2L4Lantern": stk.cage.M2L4Lantern,
        "M3L3Triangle": stk.cage.M3L3Triangle,
        "M3L6": stk.cage.M3L6,
        "M4L4Square": stk.cage.M4L4Square,
        "M4L4Tetrahedron": stk.cage.M4L4Tetrahedron,
        "M4L6TetrahedronSpacer": stk.cage.M4L6TetrahedronSpacer,
        "M4L6Tetrahedron": stk.cage.M4L6Tetrahedron,
        "M4L8": stk.cage.M4L8,
        "M4L8x": stk.cage.M4L8x,
        "M4L82": stk.cage.M4L82,
        "M6L2L3Prism": stk.cage.M6L2L3Prism,
        "M6L12Cube": stk.cage.M6L12Cube,
        "M8L6Cube": stk.cage.M8L6Cube,
        "M9L18": stk.cage.M9L18,
        "M12L24": stk.cage.M12L24,
        "M24L48": stk.cage.M24L48,
    }
}

def topology_graph_options(type: str) -> list[str]:
    if type in TOPOLOGY_GRAPHS:
        return list(TOPOLOGY_GRAPHS[type].keys())
    return []
