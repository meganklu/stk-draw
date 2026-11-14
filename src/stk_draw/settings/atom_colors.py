"""
Atom Colors
===========


Light and dark mode atom color schemes shared by the RDKit 2D drawings
and the molecule 3D views.

Colors are based on the Jmol (CPK) scheme.
Each color is then adjusted against the view background so it stays visible
(darkened toward black in light mode and lightened toward white in dark mode).

Atom highlight colors (general atom, bonders, deleters, placers) reuse the dmc
theme colors, so they follow the color mode like the rest of the UI.
"""

from dash_mantine_components import DEFAULT_THEME

from settings.theme import THEME
from utils.colors import hexadecimal_to_rgb

# Backgrounds of the views
LIGHT_BACKGROUND = (255, 255, 255)
DARK_BACKGROUND = (36, 36, 36)

# Minimum WCAG contrast ratio between an atom color and the background
MIN_CONTRAST = 3.0

# Jmol colors by atomic number, -1 is for elements not in the table
# https://jmol.sourceforge.net/jscolors/
JMOL_COLORS = {
    -1: "FF1493",
    1: "FFFFFF", 2: "D9FFFF", 3: "CC80FF", 4: "C2FF00", 5: "FFB5B5",
    6: "909090", 7: "3050F8", 8: "FF0D0D", 9: "90E050", 10: "B3E3F5",
    11: "AB5CF2", 12: "8AFF00", 13: "BFA6A6", 14: "F0C8A0", 15: "FF8000",
    16: "FFFF30", 17: "1FF01F", 18: "80D1E3", 19: "8F40D4", 20: "3DFF00",
    21: "E6E6E6", 22: "BFC2C7", 23: "A6A6AB", 24: "8A99C7", 25: "9C7AC7",
    26: "E06633", 27: "F090A0", 28: "50D050", 29: "C88033", 30: "7D80B0",
    31: "C28F8F", 32: "668F8F", 33: "BD80E3", 34: "FFA100", 35: "A62929",
    36: "5CB8D1", 37: "702EB0", 38: "00FF00", 39: "94FFFF", 40: "94E0E0",
    41: "73C2C9", 42: "54B5B5", 43: "3B9E9E", 44: "248F8F", 45: "0A7D8C",
    46: "006985", 47: "C0C0C0", 48: "FFD98F", 49: "A67573", 50: "668080",
    51: "9E63B5", 52: "D47A00", 53: "940094", 54: "429EB0", 55: "57178F",
    56: "00C900", 57: "70D4FF", 58: "FFFFC7", 59: "D9FFC7", 60: "C7FFC7",
    61: "A3FFC7", 62: "8FFFC7", 63: "61FFC7", 64: "45FFC7", 65: "30FFC7",
    66: "1FFFC7", 67: "00FF9C", 68: "00E675", 69: "00D452", 70: "00BF38",
    71: "00AB24", 72: "4DC2FF", 73: "4DA6FF", 74: "2194D6", 75: "267DAB",
    76: "266696", 77: "175487", 78: "D0D0E0", 79: "FFD123", 80: "B8B8D0",
    81: "A6544D", 82: "575961", 83: "9E4FB5", 84: "AB5C00", 85: "754F45",
    86: "428296", 87: "420066", 88: "007D00", 89: "70ABFA", 90: "00BAFF",
    91: "00A1FF", 92: "008FFF", 93: "0080FF", 94: "006BFF", 95: "545CF2",
    96: "785CE3", 97: "8A4FE3", 98: "A136D4", 99: "B31FD4", 100: "B31FBA",
    101: "B30DA6", 102: "BD0D87", 103: "C70066", 104: "CC0059", 105: "D1004F",
    106: "D90045", 107: "E00038", 108: "E6002E", 109: "EB0026",
}

# Colors used as is instead of the adjusted Jmol color
# Carbon is near black in light mode
LIGHT_OVERRIDES = {6: (51, 51, 51)}
DARK_OVERRIDES = {}


def _luminance(rgb: tuple[int, int, int]) -> float:
    """WCAG relative luminance of an RGB 0-255 color."""
    channels = []
    for c in rgb:
        c = c / 255
        channels.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def _contrast(rgb1: tuple[int, int, int], rgb2: tuple[int, int, int]) -> float:
    l1, l2 = sorted((_luminance(rgb1), _luminance(rgb2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def _mix(
    rgb: tuple[int, int, int], target: tuple[int, int, int], t: float
) -> tuple[int, int, int]:
    return tuple(round(c + (tc - c) * t) for c, tc in zip(rgb, target))


def _ensure_contrast(
    rgb: tuple[int, int, int], background: tuple[int, int, int]
) -> tuple[int, int, int]:
    """
    Mix the color toward black (light background) or white (dark background)
    by the smallest amount that reaches MIN_CONTRAST with the background.
    """
    if _contrast(rgb, background) >= MIN_CONTRAST:
        return rgb
    target = (0, 0, 0) if _luminance(background) > 0.5 else (255, 255, 255)
    low, high = 0.0, 1.0
    for _ in range(20):
        mid = (low + high) / 2
        if _contrast(_mix(rgb, target, mid), background) >= MIN_CONTRAST:
            high = mid
        else:
            low = mid
    return _mix(rgb, target, high)


def _make_scheme(
    background: tuple[int, int, int], overrides: dict[int, tuple[int, int, int]]
) -> dict[int, tuple[int, int, int]]:
    scheme = {
        atomic_number: _ensure_contrast(hexadecimal_to_rgb(hex_color), background)
        for atomic_number, hex_color in JMOL_COLORS.items()
    }
    scheme.update(overrides)
    return scheme


# Atomic number -> RGB 0-255
LIGHT_ATOM_COLOR_SCHEME = _make_scheme(LIGHT_BACKGROUND, LIGHT_OVERRIDES)
DARK_ATOM_COLOR_SCHEME = _make_scheme(DARK_BACKGROUND, DARK_OVERRIDES)


def get_atom_color_scheme(color_mode: str) -> dict[int, tuple[int, int, int]]:
    """Atom color scheme for light mode (switch on) or dark mode (switch off)."""
    return LIGHT_ATOM_COLOR_SCHEME if color_mode == "light" else DARK_ATOM_COLOR_SCHEME


def get_atom_color(atomic_number: int, color_mode: str) -> tuple[int, int, int]:
    """RGB 0-255 color of an element, falling back to the -1 entry."""
    scheme = get_atom_color_scheme(color_mode)
    return scheme.get(atomic_number, scheme[-1])


def _theme_filled_color(name: str, color_mode: str) -> tuple[int, int, int]:
    """
    RGB 0-255 of a dmc theme color's filled variant (--mantine-color-{name}-filled),
    i.e. the theme's primaryShade for the color mode (shade 6 in light mode and
    8 in dark mode by default). Custom THEME colors take precedence over the
    Mantine defaults.
    """
    colors = {**DEFAULT_THEME["colors"], **THEME.get("colors", {})}
    primary_shade = THEME.get("primaryShade", DEFAULT_THEME["primaryShade"])
    if isinstance(primary_shade, dict):
        primary_shade = primary_shade[color_mode]
    return hexadecimal_to_rgb(colors[name][primary_shade])


# Highlight kind -> dmc theme color name
HIGHLIGHT_THEME_COLORS = {
    "atom": "blue",  # general atom (e.g., single atom functional group)
    "bonders": "teal",
    "deleters": "orange",
    "placers": "purple",
}

# Highlight kind -> RGB 0-255, per color mode
LIGHT_HIGHLIGHT_COLORS = {
    kind: _theme_filled_color(name, "light")
    for kind, name in HIGHLIGHT_THEME_COLORS.items()
}
DARK_HIGHLIGHT_COLORS = {
    kind: _theme_filled_color(name, "dark")
    for kind, name in HIGHLIGHT_THEME_COLORS.items()
}


def get_highlight_colors(color_mode: str) -> dict[str, tuple[int, int, int]]:
    """Highlight kind -> RGB 0-255 color for the color mode."""
    return LIGHT_HIGHLIGHT_COLORS if color_mode == "light" else DARK_HIGHLIGHT_COLORS


def get_rdkit_highlight_color(
    kind: str, color_mode: str
) -> tuple[float, float, float]:
    """Highlight color of a kind as RGB 0-1 floats for RDKit."""
    return tuple(c / 255 for c in get_highlight_colors(color_mode)[kind])


def get_rdkit_atom_palette(
    color_mode: str,
) -> dict[int, tuple[float, float, float]]:
    """Atom color scheme as RGB 0-1 floats for MolDrawOptions.setAtomPalette."""
    return {
        atomic_number: tuple(c / 255 for c in rgb)
        for atomic_number, rgb in get_atom_color_scheme(color_mode).items()
    }
