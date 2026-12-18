"""
Utilities for the callback context
==================================


This module defines functions for reading Dash's callback context.
"""

from dash import ctx


def triggered_value(values: list):
    """The value of the pattern-matching ``ALL`` input that triggered the
    callback.

    ``ctx.triggered[0]["value"]`` is ``None`` when the input's id has a
    non-ASCII character (e.g., a building block named ``L2′``): Dash looks
    the value up with an id string where it is escaped, but the browser
    sends it unescaped. Matching ``ctx.triggered_id`` with the ids of the
    inputs works for any id.

    Args:
        values: The values of the callback's first input, which is an
            ``ALL`` input.
    """
    ids = [item["id"] for item in ctx.inputs_list[0]]
    return values[ids.index(ctx.triggered_id)]
