"""TEX Yoda2 keyboard model definition.

Matrix positions and defaults verified against program.tex.com.tw/yoda2/.
"""

from tex_config.keyboards import (
    KeyboardModel,
    LayoutDefaults,
    register_keyboard,
)

YODA2_MATRIX: dict[str, int] = {
    # Row 0 - bottom row (l_ctrl, l_win, l_alt, space, r_alt, app, fn, r_ctrl)
    "left_control": 0x00,  # colRow "0,0"
    "left_win": 0x08,  # colRow "1,0"
    "left_alt": 0x10,  # colRow "2,0"
    "spacebar": 0x18,  # colRow "3,0"
    "right_alt": 0x20,  # colRow "4,0"
    "application": 0x28,  # colRow "5,0"
    "fn_key": 0x30,  # colRow "6,0" — dedicated TEX FN key (G12)
    "right_control": 0x38,  # colRow "7,0"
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
    "capslock": 0x2C,  # colRow "5,4"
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
    "international3": 0x2E,  # colRow "5,6" — JIS Yen key / DIY split backspace
    "backspace": 0x36,  # colRow "6,6"
    "tab": 0x3E,  # colRow "7,6"
    # Row 7
    "grave": 0x07,  # colRow "0,7"
    "1": 0x0F,  # colRow "1,7"
    "2": 0x17,  # colRow "2,7"
    "3": 0x1F,  # colRow "3,7"
    "4": 0x27,  # colRow "4,7"
    "5": 0x2F,  # colRow "5,7"
    "6": 0x37,  # colRow "6,7"
    "7": 0x3F,  # colRow "7,7"
    # Column 8 — F-row left + escape + mouse buttons
    "f4": 0x40,  # colRow "8,0"
    "f3": 0x41,  # colRow "8,1"
    "f2": 0x42,  # colRow "8,2"
    "f1": 0x43,  # colRow "8,3"
    "escape": 0x44,  # colRow "8,4"
    "mouse_left": 0x45,  # colRow "8,5" (G9)
    "mouse_middle": 0x46,  # colRow "8,6" (G10)
    "mouse_right": 0x47,  # colRow "8,7" (G11)
    # Column 9 — F-row mid
    "f6": 0x4E,  # colRow "9,6"
    "f5": 0x4F,  # colRow "9,7"
    # Column 10 — F-row right + nav
    "page_down": 0x50,  # colRow "10,0"
    "end": 0x51,  # colRow "10,1"
    "delete": 0x52,  # colRow "10,2"
    "f11": 0x53,  # colRow "10,3"
    "f10": 0x54,  # colRow "10,4"
    "f9": 0x55,  # colRow "10,5"
    "f8": 0x56,  # colRow "10,6"
    "f7": 0x57,  # colRow "10,7"
    # Column 11 — arrows + nav cluster
    "right_arrow": 0x58,  # colRow "11,0"
    "down_arrow": 0x59,  # colRow "11,1"
    "left_arrow": 0x5A,  # colRow "11,2"
    "page_up": 0x5B,  # colRow "11,3"
    "home": 0x5C,  # colRow "11,4"
    "insert": 0x5D,  # colRow "11,5"
    "pause": 0x5E,  # colRow "11,6"
    "scroll_lock": 0x5F,  # colRow "11,7"
    # Column 12 — cursor cluster + media (no 12,3 — Yoda2 has no physical F12 key)
    "web_forward": 0x60,  # colRow "12,0"
    "up_arrow": 0x61,  # colRow "12,1"
    "web_back": 0x62,  # colRow "12,2"
    "print_screen": 0x64,  # colRow "12,4"
    "mute": 0x65,  # colRow "12,5"
    "vol_down": 0x66,  # colRow "12,6"
    "vol_up": 0x67,  # colRow "12,7"
    # Column 13 — JIS-only bottom row keys
    "international2": 0x6E,  # colRow "13,6" — JIS Katakana/Hiragana
    "international5": 0x6F,  # colRow "13,7" — JIS Muhenkan
}

_YODA2_FN1_DEFAULTS: dict[str, str] = {
    "left_arrow": "prev_track",
    "down_arrow": "play_pause",
    "right_arrow": "next_track",
    "up_arrow": "stop",
    "escape": "shinobi_esc_fn",
    "mute": "mute_fn",
    "vol_down": "vol_down_fn",
    "vol_up": "vol_up_fn",
}

_ANSI_DEFAULTS = LayoutDefaults(
    fn_positions={"fn1": [0x20, 0x46]},  # right_alt + mouse_middle
    fn1_defaults=_YODA2_FN1_DEFAULTS,
)

_ISO_KEY_ASSIGNMENTS: dict[tuple[str, str], str] = {
    ("fn_key", "normal"): "right_alt",
    ("backslash", "normal"): "enter",
    ("enter", "normal"): "backslash",
}

_ISO_DEFAULTS = LayoutDefaults(
    key_assignments=_ISO_KEY_ASSIGNMENTS,
    fn_positions={"fn1": [0x20, 0x46]},
    fn1_defaults=_YODA2_FN1_DEFAULTS,
)

_JIS_KEY_ASSIGNMENTS: dict[tuple[str, str], str] = {
    ("fn_key", "normal"): "right_alt",
    ("backslash", "normal"): "enter",
    ("enter", "normal"): "backslash",
}

_JIS_DEFAULTS = LayoutDefaults(
    key_assignments=_JIS_KEY_ASSIGNMENTS,
    fn_positions={"fn1": [0x20, 0x46]},
    fn1_defaults=_YODA2_FN1_DEFAULTS,
)

YODA2 = KeyboardModel(
    name="yoda2",
    supported_layouts=["ansi", "iso", "jis"],
    matrix=YODA2_MATRIX,
    available_keys=list(YODA2_MATRIX.keys()),
    _defaults={"ansi": _ANSI_DEFAULTS, "iso": _ISO_DEFAULTS, "jis": _JIS_DEFAULTS},
)

register_keyboard(YODA2)
