import stk

TOPOLOGY_GRAPHS = {
    "cage": {
        "one_plus_one": stk.cage.OnePlusOne,
        "two_plus_two": stk.cage.TwoPlusTwo,
        "two_plus_three": stk.cage.TwoPlusThree,
        "two_plus_four": stk.cage.TwoPlusFour,
        "three_plus_six": stk.cage.ThreePlusSix,
        "four_plus_four": stk.cage.FourPlusFour,
        "four_plus_six": stk.cage.FourPlusSix,
        "four_plus_six2": stk.cage.FourPlusSix2,
        "four_plus_eight": stk.cage.FourPlusEight,
        "five_plus_ten": stk.cage.FivePlusTen,
        "six_plus_eight": stk.cage.SixPlusEight,
        "six_plus_nine": stk.cage.SixPlusNine,
        "six_plus_twelve": stk.cage.SixPlusTwelve,
        "eight_plus_twelve": stk.cage.EightPlusTwelve,
        "eight_plus_sixteen": stk.cage.EightPlusSixteen,
        "ten_plus_twenty": stk.cage.TenPlusTwenty,
        "twelve_plus_thirty": stk.cage.TwelvePlusThirty,
        "twenty_plus_thirty": stk.cage.TwentyPlusThirty,
        "m2_l4_lantern": stk.cage.M2L4Lantern,
        "m3_l3_triangle": stk.cage.M3L3Triangle,
        "m3_l6": stk.cage.M3L6,
        "m4_l4_square": stk.cage.M4L4Square,
        "m4_l4_tetrahedron": stk.cage.M4L4Tetrahedron,
        "m4_l6_tetrahedron_spacer": stk.cage.M4L6TetrahedronSpacer,
        "m4_l6_tetrahedron": stk.cage.M4L6Tetrahedron,
        "m4_l8": stk.cage.M4L8,
        "m4_l8x": stk.cage.M4L8x,
        "m4_l82": stk.cage.M4L82,
        "m6_l2_l3_prism": stk.cage.M6L2L3Prism,
        "m6_l12_cube": stk.cage.M6L12Cube,
        "m8_l6_cube": stk.cage.M8L6Cube,
        "m9_l18": stk.cage.M9L18,
        "m12_l24": stk.cage.M12L24,
        "m24_l48": stk.cage.M24L48,
    }
}

def topology_graph_options(type: str) -> list[str]:
    if type in TOPOLOGY_GRAPHS:
        return list(TOPOLOGY_GRAPHS[type].keys())
    return []
