"""TEX Shura keyboard model definition.

Matrix positions and defaults verified against program.tex.com.tw/shura/.
"""

from tex_config.keyboards import (
    KeyboardModel,
    LayoutDefaults,
    register_keyboard,
)

SHURA_MATRIX: dict[str, int] = {
    # Row 0 - bottom row (l_ctrl, l_win, l_alt, space, r_alt, r_win, r_ctrl)
    "left_control": 0x00,  # colRow "0,0"
    "left_win": 0x08,  # colRow "1,0"
    "left_alt": 0x10,  # colRow "2,0"
    "international5": 0x18,  # colRow "3,0" — JIS Muhenkan (ANSI: unused gap)
    "spacebar": 0x20,  # colRow "4,0"
    "international2": 0x28,  # colRow "5,0" — JIS Katakana (ANSI: unused gap)
    "right_alt": 0x30,  # colRow "6,0"
    "right_win": 0x38,  # colRow "7,0"
    "right_control": 0x40,  # colRow "8,0"
    # Row 1
    "b": 0x01,  # colRow "0,1"
    "n": 0x09,  # colRow "1,1"
    "m": 0x11,  # colRow "2,1"
    "comma": 0x19,  # colRow "3,1"
    "dot": 0x21,  # colRow "4,1"
    "slash": 0x29,  # colRow "5,1"
    "right_shift": 0x31,  # colRow "6,1"
    "international1": 0x39,  # colRow "7,1" — JIS Ro key
    # Row 2
    "apostrophe": 0x02,  # colRow "0,2"
    "enter": 0x0A,  # colRow "1,2"
    "left_shift": 0x12,  # colRow "2,2"
    "non_us_backslash": 0x1A,  # colRow "3,2" — ISO key next to left shift
    "z": 0x22,  # colRow "4,2"
    "x": 0x2A,  # colRow "5,2"
    "c": 0x32,  # colRow "6,2"
    "v": 0x3A,  # colRow "7,2"
    # Row 3
    "d": 0x03,  # colRow "0,3"
    "f": 0x0B,  # colRow "1,3"
    "g": 0x13,  # colRow "2,3"
    "h": 0x1B,  # colRow "3,3"
    "j": 0x23,  # colRow "4,3"
    "k": 0x2B,  # colRow "5,3"
    "l": 0x33,  # colRow "6,3"
    "semicolon": 0x3B,  # colRow "7,3"
    # Row 4
    "o": 0x04,  # colRow "0,4"
    "p": 0x0C,  # colRow "1,4"
    "left_bracket": 0x14,  # colRow "2,4"
    "right_bracket": 0x1C,  # colRow "3,4"
    "backslash": 0x24,  # colRow "4,4"
    "capslock": 0x2C,  # colRow "5,4" — doubles as FN1 key on Shura
    "a": 0x34,  # colRow "6,4"
    "s": 0x3C,  # colRow "7,4"
    # Row 5
    "q": 0x05,  # colRow "0,5"
    "w": 0x0D,  # colRow "1,5"
    "e": 0x15,  # colRow "2,5"
    "r": 0x1D,  # colRow "3,5"
    "t": 0x25,  # colRow "4,5"
    "y": 0x2D,  # colRow "5,5"
    "u": 0x35,  # colRow "6,5"
    "i": 0x3D,  # colRow "7,5"
    # Row 6
    "8": 0x06,  # colRow "0,6"
    "9": 0x0E,  # colRow "1,6"
    "0": 0x16,  # colRow "2,6"
    "minus": 0x1E,  # colRow "3,6"
    "equal": 0x26,  # colRow "4,6"
    "international3": 0x2E,  # colRow "5,6" — JIS Yen key
    "backspace": 0x36,  # colRow "6,6"
    "tab": 0x3E,  # colRow "7,6"
    # Row 7
    "escape": 0x07,  # colRow "0,7" — no separate escape, top-left of number row
    "1": 0x0F,  # colRow "1,7"
    "2": 0x17,  # colRow "2,7"
    "3": 0x1F,  # colRow "3,7"
    "4": 0x27,  # colRow "4,7"
    "5": 0x2F,  # colRow "5,7"
    "6": 0x37,  # colRow "6,7"
    "7": 0x3F,  # colRow "7,7"
    # Extended — mouse buttons
    "mouse_right": 0x45,  # colRow "8,5"
    "mouse_middle": 0x46,  # colRow "8,6"
    "mouse_left": 0x47,  # colRow "8,7"
    # Extended — arrow keys + nav
    "right_arrow": 0x49,  # colRow "9,1"
    "left_arrow": 0x4A,  # colRow "9,2"
    "down_arrow": 0x4B,  # colRow "9,3"
    "up_arrow": 0x4C,  # colRow "9,4"
    "page_down": 0x4E,  # colRow "9,6"
    "page_up": 0x4F,  # colRow "9,7"
}

_SHURA_FN1_DEFAULTS: dict[str, str] = {
    # Number row → F-keys
    "escape": "grave",
    "1": "f1",
    "2": "f2",
    "3": "f3",
    "4": "f4",
    "5": "f5",
    "6": "f6",
    "7": "f7",
    "8": "f8",
    "9": "f9",
    "0": "f10",
    "minus": "f11",
    "equal": "f12",
    "backspace": "delete",
    # Tab row
    "tab": "capslock",
    "q": "mute",
    "w": "vol_down",
    "e": "vol_up",
    "u": "print_screen",
    "i": "insert",
    # Arrow cluster
    "left_arrow": "home",
    "down_arrow": "page_down",
    "right_arrow": "end",
    "up_arrow": "page_up",
}

_ANSI_DEFAULTS = LayoutDefaults(
    fn_positions={"fn1": [0x2C, 0x46]},  # capslock + mouse_middle
    fn1_defaults=_SHURA_FN1_DEFAULTS,
)

_SHURA_ISO_KEY_ASSIGNMENTS: dict[tuple[str, str], str] = {
    ("backslash", "normal"): "enter",
    ("enter", "normal"): "backslash",
}

_ISO_DEFAULTS = LayoutDefaults(
    key_assignments=_SHURA_ISO_KEY_ASSIGNMENTS,
    fn_positions={"fn1": [0x2C, 0x46]},
    fn1_defaults=_SHURA_FN1_DEFAULTS,
)

_SHURA_JIS_KEY_ASSIGNMENTS: dict[tuple[str, str], str] = {
    ("escape", "normal"): "grave",
    ("backslash", "normal"): "enter",
    ("enter", "normal"): "backslash",
}

_JIS_DEFAULTS = LayoutDefaults(
    key_assignments=_SHURA_JIS_KEY_ASSIGNMENTS,
    fn_positions={"fn1": [0x2C, 0x46]},
    fn1_defaults=_SHURA_FN1_DEFAULTS,
)

SHURA = KeyboardModel(
    name="shura",
    supported_layouts=["ansi", "iso", "jis"],
    matrix=SHURA_MATRIX,
    available_keys=list(SHURA_MATRIX.keys()),
    _defaults={"ansi": _ANSI_DEFAULTS, "iso": _ISO_DEFAULTS, "jis": _JIS_DEFAULTS},
)

register_keyboard(SHURA)
