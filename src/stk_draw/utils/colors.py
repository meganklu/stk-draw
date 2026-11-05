"""
Utilities for colors
=========


This module defines functions for colors.
"""


def hexadecimal_to_rgb(hexadecimal):
    hexadecimal = hexadecimal.lstrip("#")
    return tuple(int(hexadecimal[i : i + 2], 16) for i in (0, 2, 4))
