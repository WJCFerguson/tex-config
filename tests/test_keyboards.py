"""Tests for keyboard model infrastructure and Shinobi definition."""

import pytest

from tex_config.keyboards import KEYBOARDS, KeyboardModel, LayoutDefaults


class TestKeyboardRegistry:
    def test_shinobi_registered(self) -> None:
        assert "shinobi" in KEYBOARDS

    def test_shinobi_is_keyboard_model(self) -> None:
        assert isinstance(KEYBOARDS["shinobi"], KeyboardModel)


class TestShinobiModel:
    @pytest.fixture()
    def shinobi(self) -> KeyboardModel:
        return KEYBOARDS["shinobi"]

    def test_supported_layouts(self, shinobi: KeyboardModel) -> None:
        assert shinobi.supported_layouts == ["ansi"]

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
        assert yoda2.supported_layouts == ["ansi"]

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

    def test_matrix_split_backspace(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["split_backspace"] == 0x2E  # DIY split backspace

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

    def test_matrix_key_count(self, yoda2: KeyboardModel) -> None:
        # 62 main + 8 col8 + 2 col9 + 8 col10 + 8 col11 + 7 col12 = 95
        assert len(yoda2.matrix) == 95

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
        assert shura.supported_layouts == ["ansi"]

    def test_shura_has_matrix(self, shura: KeyboardModel) -> None:
        assert shura.matrix["right_control"] == 0x40

    def test_shura_no_mouse_buttons(self, shura: KeyboardModel) -> None:
        assert "mouse_left" not in shura.matrix
        assert "mouse_right" not in shura.matrix
