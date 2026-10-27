"""
Utilities for colors
=========


This module defines functions for colors.
"""


def clamp(x):
    return max(0, min(x, 255))


def rgb_to_hexadecimal(rgb):
    return "#{0:02x}{1:02x}{2:02x}".format(
        clamp(rgb[0]), clamp(rgb[1]), clamp(rgb[2])
    )
