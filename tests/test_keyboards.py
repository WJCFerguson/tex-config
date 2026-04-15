"""Tests for keyboard model infrastructure and Shinobi definition."""

import pytest

from tex_config.keyboards import KEYBOARDS, KeyboardModel, LayoutDefaults


class TestKeyboardRegistry:
    def test_shinobi_registered(self) -> None:
        assert "shinobi" in KEYBOARDS

    def test_shinobi_is_keyboard_model(self) -> None:
        assert isinstance(KEYBOARDS["shinobi"], KeyboardModel)

    def test_kodachi_registered(self) -> None:
        assert "kodachi" in KEYBOARDS

    def test_four_keyboards_registered(self) -> None:
        assert len(KEYBOARDS) == 4


class TestShinobiModel:
    @pytest.fixture()
    def shinobi(self) -> KeyboardModel:
        return KEYBOARDS["shinobi"]

    def test_supported_layouts(self, shinobi: KeyboardModel) -> None:
        assert shinobi.supported_layouts == ["ansi", "iso", "jis"]

    def test_matrix_capslock(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["capslock"] == 0x2C

    def test_matrix_left_control(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["left_control"] == 0x00

    def test_matrix_spacebar(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["spacebar"] == 0x18

    def test_matrix_a(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["a"] == 0x34

    def test_get_defaults_ansi_returns_layout_defaults(
        self,
        shinobi: KeyboardModel,
    ) -> None:
        defaults = shinobi.get_defaults("ansi")
        assert isinstance(defaults, LayoutDefaults)

    def test_get_defaults_ansi_has_fn_positions(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("ansi")
        assert defaults.fn_positions

    def test_fn1_positions_profile1_has_two_entries(
        self,
        shinobi: KeyboardModel,
    ) -> None:
        defaults = shinobi.get_defaults("ansi")
        assert len(defaults.fn_positions["fn1"]) >= 2

    def test_fn1_defaults_left_arrow(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("ansi")
        assert defaults.fn1_defaults["left_arrow"] == "prev_track"

    def test_fn1_defaults_escape(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("ansi")
        assert defaults.fn1_defaults["escape"] == "shinobi_esc_fn"

    # ISO/JIS matrix positions
    def test_matrix_non_us_backslash(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["non_us_backslash"] == 0x1A  # colRow "3,2" — ISO key

    def test_matrix_international1(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["international1"] == 0x39  # colRow "7,1" — JIS Ro

    def test_matrix_international3(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["international3"] == 0x2E  # colRow "5,6" — JIS Yen

    def test_matrix_international5(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["international5"] == 0x6F  # colRow "13,7" — JIS Muhenkan

    def test_matrix_international2(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["international2"] == 0x6E  # colRow "13,6" — JIS Katakana

    # ISO defaults
    def test_iso_fn_key_sends_right_alt(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("iso")
        assert defaults.key_assignments[("fn_key", "normal")] == "right_alt"

    def test_iso_backslash_sends_enter(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("iso")
        assert defaults.key_assignments[("backslash", "normal")] == "enter"

    def test_iso_enter_sends_backslash(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("iso")
        assert defaults.key_assignments[("enter", "normal")] == "backslash"

    def test_iso_fn_positions_same_as_ansi(self, shinobi: KeyboardModel) -> None:
        ansi = shinobi.get_defaults("ansi")
        iso = shinobi.get_defaults("iso")
        assert iso.fn_positions == ansi.fn_positions

    def test_iso_fn1_defaults_same_as_ansi(self, shinobi: KeyboardModel) -> None:
        ansi = shinobi.get_defaults("ansi")
        iso = shinobi.get_defaults("iso")
        assert iso.fn1_defaults == ansi.fn1_defaults

    # JIS defaults
    def test_jis_fn_key_sends_right_alt(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("jis")
        assert defaults.key_assignments[("fn_key", "normal")] == "right_alt"

    def test_jis_backslash_sends_enter(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("jis")
        assert defaults.key_assignments[("backslash", "normal")] == "enter"

    def test_jis_enter_sends_backslash(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("jis")
        assert defaults.key_assignments[("enter", "normal")] == "backslash"

    def test_jis_fn_positions_same_as_ansi(self, shinobi: KeyboardModel) -> None:
        ansi = shinobi.get_defaults("ansi")
        jis = shinobi.get_defaults("jis")
        assert jis.fn_positions == ansi.fn_positions

    def test_get_defaults_bad_layout_raises(self, shinobi: KeyboardModel) -> None:
        with pytest.raises(KeyError, match="bad_layout"):
            shinobi.get_defaults("bad_layout")


class TestYoda2Model:
    @pytest.fixture()
    def yoda2(self) -> KeyboardModel:
        return KEYBOARDS["yoda2"]

    def test_yoda2_registered(self) -> None:
        assert "yoda2" in KEYBOARDS

    def test_yoda2_supported_layouts(self, yoda2: KeyboardModel) -> None:
        assert yoda2.supported_layouts == ["ansi", "iso", "jis"]

    def test_iso_fn_key_sends_right_alt(self, yoda2: KeyboardModel) -> None:
        defaults = yoda2.get_defaults("iso")
        assert defaults.key_assignments[("fn_key", "normal")] == "right_alt"

    def test_iso_fn_positions_same_as_ansi(self, yoda2: KeyboardModel) -> None:
        ansi = yoda2.get_defaults("ansi")
        iso = yoda2.get_defaults("iso")
        assert iso.fn_positions == ansi.fn_positions

    # Bottom row — the keys that were wrong
    def test_matrix_right_alt(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["right_alt"] == 0x20  # colRow "4,0"

    def test_matrix_application(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["application"] == 0x28  # colRow "5,0"

    def test_matrix_fn_key(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["fn_key"] == 0x30  # colRow "6,0"

    def test_no_right_win(self, yoda2: KeyboardModel) -> None:
        assert "right_win" not in yoda2.matrix

    # Shared keys still correct
    def test_matrix_a(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["a"] == 0x34

    def test_matrix_spacebar(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["spacebar"] == 0x18

    def test_matrix_international3(self, yoda2: KeyboardModel) -> None:
        assert (
            yoda2.matrix["international3"] == 0x2E
        )  # colRow "5,6" — JIS Yen / split backspace

    def test_matrix_grave(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["grave"] == 0x07  # colRow "0,7"

    # Extended keys that were missing
    def test_matrix_escape(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["escape"] == 0x44  # colRow "8,4"

    def test_matrix_f1(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["f1"] == 0x43  # colRow "8,3"

    def test_matrix_f5(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["f5"] == 0x4F  # colRow "9,7"

    def test_matrix_home(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["home"] == 0x5C  # colRow "11,4"

    def test_matrix_left_arrow(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["left_arrow"] == 0x5A  # colRow "11,2"

    def test_matrix_mute(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["mute"] == 0x65  # colRow "12,5"

    # ISO/JIS matrix positions
    def test_matrix_non_us_backslash(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["non_us_backslash"] == 0x1A  # colRow "3,2"

    def test_matrix_international1(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["international1"] == 0x39  # colRow "7,1"

    def test_matrix_international5(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["international5"] == 0x6F  # colRow "13,7"

    def test_matrix_international2(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["international2"] == 0x6E  # colRow "13,6"

    def test_matrix_key_count(self, yoda2: KeyboardModel) -> None:
        # 95 ANSI + 4 ISO/JIS positions = 99 (split_backspace renamed to international3)
        assert len(yoda2.matrix) == 99

    # FN positions
    def test_fn1_positions(self, yoda2: KeyboardModel) -> None:
        defaults = yoda2.get_defaults("ansi")
        assert defaults.fn_positions["fn1"] == [0x20, 0x46]

    # FN1 defaults
    def test_fn1_default_left_arrow(self, yoda2: KeyboardModel) -> None:
        defaults = yoda2.get_defaults("ansi")
        assert defaults.fn1_defaults["left_arrow"] == "prev_track"

    def test_fn1_default_escape(self, yoda2: KeyboardModel) -> None:
        defaults = yoda2.get_defaults("ansi")
        assert defaults.fn1_defaults["escape"] == "shinobi_esc_fn"

    def test_fn1_default_mute(self, yoda2: KeyboardModel) -> None:
        defaults = yoda2.get_defaults("ansi")
        assert defaults.fn1_defaults["mute"] == "mute_fn"


class TestShuraModel:
    @pytest.fixture()
    def shura(self) -> KeyboardModel:
        return KEYBOARDS["shura"]

    def test_shura_registered(self) -> None:
        assert "shura" in KEYBOARDS

    def test_shura_supported_layouts(self, shura: KeyboardModel) -> None:
        assert shura.supported_layouts == ["ansi", "iso", "jis"]

    def test_iso_backslash_sends_enter(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("iso")
        assert defaults.key_assignments[("backslash", "normal")] == "enter"

    def test_jis_escape_sends_grave(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("jis")
        assert defaults.key_assignments[("escape", "normal")] == "grave"

    def test_iso_fn_positions_same_as_ansi(self, shura: KeyboardModel) -> None:
        ansi = shura.get_defaults("ansi")
        iso = shura.get_defaults("iso")
        assert iso.fn_positions == ansi.fn_positions

    # Bottom row corrections
    def test_matrix_spacebar(self, shura: KeyboardModel) -> None:
        assert shura.matrix["spacebar"] == 0x20  # colRow "4,0"

    def test_matrix_right_alt(self, shura: KeyboardModel) -> None:
        assert shura.matrix["right_alt"] == 0x30  # colRow "6,0"

    def test_matrix_right_win(self, shura: KeyboardModel) -> None:
        assert shura.matrix["right_win"] == 0x38  # colRow "7,0"

    def test_matrix_right_control(self, shura: KeyboardModel) -> None:
        assert shura.matrix["right_control"] == 0x40  # colRow "8,0"

    # Arrow key corrections
    def test_matrix_left_arrow(self, shura: KeyboardModel) -> None:
        assert shura.matrix["left_arrow"] == 0x4A  # colRow "9,2"

    def test_matrix_down_arrow(self, shura: KeyboardModel) -> None:
        assert shura.matrix["down_arrow"] == 0x4B  # colRow "9,3"

    def test_matrix_right_arrow(self, shura: KeyboardModel) -> None:
        assert shura.matrix["right_arrow"] == 0x49  # colRow "9,1"

    def test_matrix_up_arrow(self, shura: KeyboardModel) -> None:
        assert shura.matrix["up_arrow"] == 0x4C  # colRow "9,4"

    # Mouse buttons (now present)
    def test_matrix_mouse_left(self, shura: KeyboardModel) -> None:
        assert shura.matrix["mouse_left"] == 0x47  # colRow "8,7"

    def test_matrix_mouse_middle(self, shura: KeyboardModel) -> None:
        assert shura.matrix["mouse_middle"] == 0x46  # colRow "8,6"

    def test_matrix_mouse_right(self, shura: KeyboardModel) -> None:
        assert shura.matrix["mouse_right"] == 0x45  # colRow "8,5"

    # FN1 position — capslock + mouse_middle
    def test_fn1_positions(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn_positions["fn1"] == [0x2C, 0x46]

    # FN1 defaults
    def test_fn1_default_escape_to_grave(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn1_defaults["escape"] == "grave"

    def test_fn1_default_1_to_f1(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn1_defaults["1"] == "f1"

    def test_fn1_default_tab_to_capslock(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn1_defaults["tab"] == "capslock"

    def test_fn1_default_backspace_to_delete(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn1_defaults["backspace"] == "delete"

    def test_fn1_default_left_arrow_to_home(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn1_defaults["left_arrow"] == "home"

    def test_fn1_default_up_arrow_to_page_up(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn1_defaults["up_arrow"] == "page_up"

    # ISO/JIS matrix positions
    def test_matrix_non_us_backslash(self, shura: KeyboardModel) -> None:
        assert shura.matrix["non_us_backslash"] == 0x1A  # colRow "3,2"

    def test_matrix_international1(self, shura: KeyboardModel) -> None:
        assert shura.matrix["international1"] == 0x39  # colRow "7,1"

    def test_matrix_international3(self, shura: KeyboardModel) -> None:
        assert shura.matrix["international3"] == 0x2E  # colRow "5,6" — JIS Yen

    def test_matrix_international5(self, shura: KeyboardModel) -> None:
        assert (
            shura.matrix["international5"] == 0x18
        )  # colRow "3,0" — JIS Muhenkan (bottom row gap)

    def test_matrix_international2(self, shura: KeyboardModel) -> None:
        assert (
            shura.matrix["international2"] == 0x28
        )  # colRow "5,0" — JIS Katakana (bottom row gap)

    def test_matrix_key_count(self, shura: KeyboardModel) -> None:
        # 69 ANSI + 5 ISO/JIS = 74
        assert len(shura.matrix) == 74


class TestKodachiModel:
    @pytest.fixture()
    def kodachi(self) -> KeyboardModel:
        return KEYBOARDS["kodachi"]

    def test_kodachi_registered(self) -> None:
        assert "kodachi" in KEYBOARDS

    def test_kodachi_supported_layouts(self, kodachi: KeyboardModel) -> None:
        assert kodachi.supported_layouts == ["ansi", "iso", "jis"]

    def test_iso_fn1_positions(self, kodachi: KeyboardModel) -> None:
        defaults = kodachi.get_defaults("iso")
        assert defaults.fn_positions["fn1"] == [0x30, 0x46]

    # Same matrix as Yoda2
    def test_matrix_matches_yoda2_keys(self, kodachi: KeyboardModel) -> None:
        yoda2 = KEYBOARDS["yoda2"]
        assert set(kodachi.matrix.keys()) == set(yoda2.matrix.keys())

    def test_matrix_matches_yoda2_positions(self, kodachi: KeyboardModel) -> None:
        yoda2 = KEYBOARDS["yoda2"]
        for key, pos in kodachi.matrix.items():
            assert (
                pos == yoda2.matrix[key]
            ), f"{key}: {pos:#x} != {yoda2.matrix[key]:#x}"

    def test_matrix_fn_key(self, kodachi: KeyboardModel) -> None:
        assert kodachi.matrix["fn_key"] == 0x30

    # FN1 positions differ from Yoda2
    def test_fn1_positions(self, kodachi: KeyboardModel) -> None:
        defaults = kodachi.get_defaults("ansi")
        assert defaults.fn_positions["fn1"] == [0x30, 0x46]

    def test_fn1_positions_differ_from_yoda2(self, kodachi: KeyboardModel) -> None:
        yoda2_defaults = KEYBOARDS["yoda2"].get_defaults("ansi")
        kodachi_defaults = kodachi.get_defaults("ansi")
        assert (
            kodachi_defaults.fn_positions["fn1"] != yoda2_defaults.fn_positions["fn1"]
        )

    # FN1 defaults same as Yoda2
    def test_fn1_default_left_arrow(self, kodachi: KeyboardModel) -> None:
        defaults = kodachi.get_defaults("ansi")
        assert defaults.fn1_defaults["left_arrow"] == "prev_track"

    def test_fn1_default_escape(self, kodachi: KeyboardModel) -> None:
        defaults = kodachi.get_defaults("ansi")
        assert defaults.fn1_defaults["escape"] == "shinobi_esc_fn"
