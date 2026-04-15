"""USB HID keycode registry — single source of truth for TEX keyboards.

Maps human-readable key names to the numeric codes used by TEX firmware.
All codes come from the TEX.KEYCODE object in the web configurator.
"""

from __future__ import annotations

KEYCODES: dict[str, int] = {
    # Letters
    "a": 4,
    "b": 5,
    "c": 6,
    "d": 7,
    "e": 8,
    "f": 9,
    "g": 10,
    "h": 11,
    "i": 12,
    "j": 13,
    "k": 14,
    "l": 15,
    "m": 16,
    "n": 17,
    "o": 18,
    "p": 19,
    "q": 20,
    "r": 21,
    "s": 22,
    "t": 23,
    "u": 24,
    "v": 25,
    "w": 26,
    "x": 27,
    "y": 28,
    "z": 29,
    # Digits
    "1": 30,
    "2": 31,
    "3": 32,
    "4": 33,
    "5": 34,
    "6": 35,
    "7": 36,
    "8": 37,
    "9": 38,
    "0": 39,
    # Core keys
    "enter": 40,
    "escape": 41,
    "backspace": 42,
    "tab": 43,
    "spacebar": 44,
    "minus": 45,
    "equal": 46,
    "left_bracket": 47,
    "right_bracket": 48,
    "backslash": 49,
    "semicolon": 51,
    "apostrophe": 52,
    "grave": 53,
    "comma": 54,
    "dot": 55,
    "slash": 56,
    "capslock": 57,
    # Function keys
    "f1": 58,
    "f2": 59,
    "f3": 60,
    "f4": 61,
    "f5": 62,
    "f6": 63,
    "f7": 64,
    "f8": 65,
    "f9": 66,
    "f10": 67,
    "f11": 68,
    "f12": 69,
    # Navigation cluster
    "print_screen": 70,
    "scroll_lock": 71,
    "pause": 72,
    "insert": 73,
    "home": 74,
    "page_up": 75,
    "delete": 76,
    "end": 77,
    "page_down": 78,
    # Arrow keys
    "right_arrow": 79,
    "left_arrow": 80,
    "down_arrow": 81,
    "up_arrow": 82,
    # Numpad
    "num_lock": 83,
    "num_div": 84,
    "num_star": 85,
    "num_minus": 86,
    "num_plus": 87,
    "num_enter": 88,
    "num_1": 89,
    "num_2": 90,
    "num_3": 91,
    "num_4": 92,
    "num_5": 93,
    "num_6": 94,
    "num_7": 95,
    "num_8": 96,
    "num_9": 97,
    "num_0": 98,
    "num_dot": 99,
    # International keys (ISO)
    "non_us_hash": 50,  # CODE42 — ISO # key
    "non_us_backslash": 100,  # CODE45 — ISO <> key next to left shift
    # Misc
    "application": 101,
    "power": 102,
    "num_equal": 103,
    # Extended function keys
    "f13": 104,
    "f14": 105,
    "f15": 106,
    "f16": 107,
    "f17": 108,
    "f18": 109,
    "f19": 110,
    "f20": 111,
    "f21": 112,
    "f22": 113,
    "f23": 114,
    "f24": 115,
    # International keys (JIS)
    "international1": 135,  # CODE56 — JIS Ro (backslash/underscore)
    "international2": 136,  # CODE133 — JIS Katakana/Hiragana
    "international3": 137,  # CODE14 — JIS Yen/Pipe
    "international4": 138,  # CODE132 — JIS Henkan
    "international5": 139,  # CODE131 — JIS Muhenkan
    # Mouse keys
    "mouse_key1": 176,
    "mouse_key2": 177,
    "mouse_key3": 178,
    "mouse_key4": 179,
    "mouse_key5": 180,
    "mouse_key6": 181,
    "mouse_key7": 182,
    "mouse_key8": 183,
    "mouse_key9": 184,
    "mouse_key10": 185,
    "mouse_key11": 186,
    "mouse_key12": 187,
    "mouse_key13": 188,
    "mouse_key14": 189,
    "mouse_key15": 190,
    "mouse_key16": 191,
    # TEX special function keys (G1-G24)
    "g1": 192,
    "g2": 193,
    "g3": 194,
    "g4": 195,
    "g5": 196,
    "g6": 197,
    "g7": 198,
    "g8": 199,
    "mouse_left": 200,  # G9 — trackpoint left mouse
    "mouse_middle": 201,  # G10 — trackpoint middle mouse
    "mouse_right": 202,  # G11 — trackpoint right mouse
    "fn_key": 203,  # G12 — TEX dedicated FN key
    "g13": 204,
    "g14": 205,
    "g15": 206,
    "g16": 207,
    "g17": 208,
    "g18": 209,
    "g19": 210,
    "g20": 211,
    "g21": 212,
    "g22": 213,
    "g23": 214,
    "g24": 215,
    # Modifiers
    "left_control": 224,
    "left_shift": 225,
    "left_alt": 226,
    "left_win": 227,
    "right_control": 228,
    "right_shift": 229,
    "right_alt": 230,
    "right_win": 231,
    # TEX function layers
    "fn1": 232,
    "fn2": 222,
    "fn3": 220,
    # ACPI
    "acpi_power_down": 233,
    "acpi_sleep": 234,
    "acpi_wake": 235,
    # Media / consumer
    "media_select": 236,
    "mail": 237,
    "calculator": 238,
    "my_computer": 239,
    "play_pause": 240,
    "stop": 241,
    "prev_track": 242,
    "next_track": 243,
    "mute": 244,
    "vol_down": 245,
    "vol_up": 246,
    # Web / browser
    "web_search": 247,
    "web_home": 248,
    "web_back": 249,
    "web_forward": 250,
    "web_stop": 251,
    "web_refresh": 252,
    "web_favorite": 253,
    # Disable
    "disable": 255,
    # TEX proprietary (firmware-specific, not USB HID)
    "mute_fn": 394,
    "vol_down_fn": 395,
    "vol_up_fn": 396,
    "shinobi_esc_fn": 397,
}

# Macro target names — these are not real HID codes.
# They are sentinel values used in config files to bind a key to a macro.
# The resolver detects these and produces macro binding records instead of
# regular key changes.
MACRO_NAMES: dict[str, int] = {f"macro_{i}": i for i in range(1, 13)}


def is_macro_target(name: str) -> bool:
    """Check whether a key name is a macro target (macro_1 through macro_12)."""
    return name in MACRO_NAMES


def macro_index(name: str) -> int:
    """Return the 0-based macro index for a macro target name.

    Raises KeyError if the name is not a macro target.
    """
    return MACRO_NAMES[name] - 1


# Reverse lookup: code -> name
_CODE_TO_NAME: dict[int, str] = {code: name for name, code in KEYCODES.items()}


def name_to_code(name: str) -> int:
    """Return the numeric HID code for a human-readable key name.

    Raises KeyError if the name is not in the registry.
    """
    return KEYCODES[name]


def code_to_name(code: int) -> str:
    """Return the human-readable name for a numeric HID code.

    Raises KeyError if the code is not in the registry.
    """
    return _CODE_TO_NAME[code]


def is_valid_key_name(name: str) -> bool:
    """Check whether *name* is a valid key name (including macro targets)."""
    return name in KEYCODES or name in MACRO_NAMES


# US ANSI layout: character -> (key_name, needs_shift)
_CHAR_MAP: dict[str, tuple[str, bool]] = {}

# Lowercase letters
for _c in "abcdefghijklmnopqrstuvwxyz":
    _CHAR_MAP[_c] = (_c, False)
# Uppercase letters
for _c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    _CHAR_MAP[_c] = (_c.lower(), True)
# Digits (unshifted)
for _c in "1234567890":
    _CHAR_MAP[_c] = (_c, False)

# Shifted digit symbols: !@#$%^&*()
_SHIFTED_DIGITS: dict[str, str] = {
    "!": "1",
    "@": "2",
    "#": "3",
    "$": "4",
    "%": "5",
    "^": "6",
    "&": "7",
    "*": "8",
    "(": "9",
    ")": "0",
}
for _sym, _digit in _SHIFTED_DIGITS.items():
    _CHAR_MAP[_sym] = (_digit, True)

# Punctuation keys — unshifted and shifted pairs
_PUNCT: list[tuple[str, str, str]] = [
    # (unshifted_char, shifted_char, key_name)
    ("-", "_", "minus"),
    ("=", "+", "equal"),
    ("[", "{", "left_bracket"),
    ("]", "}", "right_bracket"),
    ("\\", "|", "backslash"),
    (";", ":", "semicolon"),
    ("'", '"', "apostrophe"),
    ("`", "~", "grave"),
    (",", "<", "comma"),
    (".", ">", "dot"),
    ("/", "?", "slash"),
]
for _unshifted, _shifted, _key in _PUNCT:
    _CHAR_MAP[_unshifted] = (_key, False)
    _CHAR_MAP[_shifted] = (_key, True)

# Whitespace
_CHAR_MAP[" "] = ("spacebar", False)
_CHAR_MAP["\n"] = ("enter", False)
_CHAR_MAP["\t"] = ("tab", False)


def char_to_key(char: str) -> tuple[str, bool]:
    """Map a single printable character to (key_name, needs_shift).

    Uses US ANSI keyboard layout. Raises ValueError for unmappable characters.
    """
    try:
        return _CHAR_MAP[char]
    except KeyError:
        msg = f"unmappable character: {char!r}"
        raise ValueError(msg) from None
