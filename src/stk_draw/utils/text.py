"""
Utilities for text
==================


This module defines functions for writing text shown in the app, such as
tooltips and notifications.
"""


def join_words(words: list[str]) -> str:
    """Join words as in a sentence: "a", "a and b", "a, b, and c"."""
    if len(words) == 1:
        return words[0]
    if len(words) == 2:
        return f"{words[0]} and {words[1]}"
    return f"{', '.join(words[:-1])}, and {words[-1]}"
