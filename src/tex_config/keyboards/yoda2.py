"""TEX Yoda2 keyboard model definition."""

from tex_config.keyboards import (
    KeyboardModel,
    LayoutDefaults,
    register_keyboard,
)

YODA2_MATRIX: dict[str, int] = {
    # Row 0 - bottom row
    "left_control": 0x00,  # colRow "0,0"
    "left_win": 0x08,  # colRow "1,0"
    "left_alt": 0x10,  # colRow "2,0"
    "spacebar": 0x18,  # colRow "3,0"
    "right_alt": 0x28,  # colRow "5,0"
    "right_win": 0x30,  # colRow "6,0"
    "right_control": 0x38,  # colRow "7,0"
    # Row 1
    "b": 0x01,  # colRow "0,1"
    "n": 0x09,  # colRow "1,1"
    "m": 0x11,  # colRow "2,1"
    "comma": 0x19,  # colRow "3,1"
    "period": 0x21,  # colRow "4,1"
    "slash": 0x29,  # colRow "5,1"
    "right_shift": 0x31,  # colRow "6,1"
    # Row 2
    "apostrophe": 0x02,  # colRow "0,2"
    "enter": 0x0A,  # colRow "1,2"
    "left_shift": 0x12,  # colRow "2,2"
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
    "grave": 0x2E,  # colRow "5,6" (DIY split backspace)
    "backspace": 0x36,  # colRow "6,6"
    "tab": 0x3E,  # colRow "7,6"
    # Row 7
    "escape": 0x07,  # colRow "0,7"
    "1": 0x0F,  # colRow "1,7"
    "2": 0x17,  # colRow "2,7"
    "3": 0x1F,  # colRow "3,7"
    "4": 0x27,  # colRow "4,7"
    "5": 0x2F,  # colRow "5,7"
    "6": 0x37,  # colRow "6,7"
    "7": 0x3F,  # colRow "7,7"
    # Extended - trackpoint buttons
    "mouse_left": 0x45,  # colRow "8,5" (G11)
    "mouse_middle": 0x46,  # colRow "8,6" (G10)
    "mouse_right": 0x47,  # colRow "8,7" (G9)
}

_YODA2_FN1_DEFAULTS: dict[str, str] = {
    "w": "up_arrow",
    "a": "left_arrow",
    "s": "down_arrow",
    "d": "right_arrow",
    "escape": "shinobi_esc_fn",  # hexFn=397 (TEX special)
}

_ANSI_DEFAULTS = LayoutDefaults(
    fn_positions={
        1: {"fn1": [0x00, 0x46]},  # left_control + mouse_middle
        2: {"fn1": [0x30, 0x46]},  # right_win + mouse_middle
        3: {"fn1": [0x30, 0x46]},  # right_win + mouse_middle
    },
    fn1_defaults=_YODA2_FN1_DEFAULTS,
)

YODA2 = KeyboardModel(
    name="yoda2",
    supported_layouts=["ansi"],
    matrix=YODA2_MATRIX,
    available_keys=list(YODA2_MATRIX.keys()),
    _defaults={"ansi": _ANSI_DEFAULTS},
)

register_keyboard(YODA2)
