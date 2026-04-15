"""Tests for the USB HID keycode registry."""

import pytest

from tex_config.keycode import (
    KEYCODES,
    char_to_key,
    code_to_name,
    is_valid_key_name,
    name_to_code,
)


class TestNameToCode:
    """name_to_code should return the correct numeric code for known keys."""

    @pytest.mark.parametrize(
        ("name", "expected_code"),
        [
            ("a", 4),
            ("z", 29),
            ("1", 30),
            ("0", 39),
            ("enter", 40),
            ("escape", 41),
            ("backspace", 42),
            ("tab", 43),
            ("spacebar", 44),
            ("minus", 45),
            ("equal", 46),
            ("left_bracket", 47),
            ("right_bracket", 48),
            ("backslash", 49),
            ("semicolon", 51),
            ("apostrophe", 52),
            ("grave", 53),
            ("comma", 54),
            ("dot", 55),
            ("slash", 56),
            ("capslock", 57),
            ("f1", 58),
            ("f12", 69),
            ("print_screen", 70),
            ("scroll_lock", 71),
            ("pause", 72),
            ("insert", 73),
            ("home", 74),
            ("page_up", 75),
            ("delete", 76),
            ("end", 77),
            ("page_down", 78),
            ("right_arrow", 79),
            ("left_arrow", 80),
            ("down_arrow", 81),
            ("up_arrow", 82),
            ("num_lock", 83),
            ("num_dot", 99),
            ("non_us_hash", 50),
            ("non_us_backslash", 100),
            ("international1", 135),
            ("international2", 136),
            ("international3", 137),
            ("international4", 138),
            ("international5", 139),
            ("left_control", 224),
            ("left_shift", 225),
            ("left_alt", 226),
            ("left_win", 227),
            ("right_control", 228),
            ("right_shift", 229),
            ("right_alt", 230),
            ("right_win", 231),
            ("fn1", 232),
            ("fn2", 222),
            ("fn3", 220),
            ("application", 101),
            ("play_pause", 240),
            ("stop", 241),
            ("prev_track", 242),
            ("next_track", 243),
            ("mute", 244),
            ("vol_down", 245),
            ("vol_up", 246),
            ("disable", 255),
            ("mouse_left", 200),
            ("mouse_middle", 201),
            ("mouse_right", 202),
        ],
    )
    def test_known_keys(self, name: str, expected_code: int) -> None:
        assert name_to_code(name) == expected_code

    def test_unknown_key_raises(self) -> None:
        with pytest.raises(KeyError):
            name_to_code("nonexistent_key")


class TestCodeToName:
    """code_to_name should round-trip for every entry in KEYCODES."""

    def test_round_trip_all(self) -> None:
        for name, code in KEYCODES.items():
            assert code_to_name(code) == name

    def test_unknown_code_raises(self) -> None:
        with pytest.raises(KeyError):
            code_to_name(9999)


class TestNoDuplicates:
    """KEYCODES must have no duplicate names or codes."""

    def test_no_duplicate_names(self) -> None:
        names = list(KEYCODES.keys())
        assert len(names) == len(set(names))

    def test_no_duplicate_codes(self) -> None:
        codes = list(KEYCODES.values())
        assert len(codes) == len(set(codes))


class TestIsValidKeyName:
    def test_valid(self) -> None:
        assert is_valid_key_name("a") is True
        assert is_valid_key_name("left_control") is True
        assert is_valid_key_name("fn1") is True

    def test_invalid(self) -> None:
        assert is_valid_key_name("bogus") is False
        assert is_valid_key_name("") is False


class TestCharToKey:
    @pytest.mark.parametrize(
        ("char", "expected_name", "expected_shift"),
        [
            ("a", "a", False),
            ("A", "a", True),
            ("z", "z", False),
            ("Z", "z", True),
            ("1", "1", False),
            ("0", "0", False),
            (" ", "spacebar", False),
            ("\n", "enter", False),
            ("\t", "tab", False),
            ("!", "1", True),
            ("@", "2", True),
            ("#", "3", True),
            ("$", "4", True),
            ("%", "5", True),
            ("^", "6", True),
            ("&", "7", True),
            ("*", "8", True),
            ("(", "9", True),
            (")", "0", True),
            ("-", "minus", False),
            ("_", "minus", True),
            ("=", "equal", False),
            ("+", "equal", True),
            ("[", "left_bracket", False),
            ("{", "left_bracket", True),
            ("]", "right_bracket", False),
            ("}", "right_bracket", True),
            ("\\", "backslash", False),
            ("|", "backslash", True),
            (";", "semicolon", False),
            (":", "semicolon", True),
            ("'", "apostrophe", False),
            ('"', "apostrophe", True),
            ("`", "grave", False),
            ("~", "grave", True),
            (",", "comma", False),
            ("<", "comma", True),
            (".", "dot", False),
            (">", "dot", True),
            ("/", "slash", False),
            ("?", "slash", True),
        ],
    )
    def test_char_mapping(
        self, char: str, expected_name: str, expected_shift: bool
    ) -> None:
        name, shift = char_to_key(char)
        assert name == expected_name
        assert shift == expected_shift

    def test_unsupported_char_raises(self) -> None:
        with pytest.raises(ValueError, match="unmappable"):
            char_to_key("\x00")

    def test_emoji_raises(self) -> None:
        with pytest.raises(ValueError):
            char_to_key("\U0001f600")
