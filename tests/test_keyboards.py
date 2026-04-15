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
        for layout in ("ansi", "iso", "jis"):
            assert layout in shinobi.supported_layouts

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
        assert len(defaults.fn_positions[1]["fn1"]) >= 2

    def test_fn1_defaults_left_arrow(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("ansi")
        assert defaults.fn1_defaults["left_arrow"] == "prev_track"

    def test_fn1_defaults_down_arrow(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("ansi")
        assert defaults.fn1_defaults["down_arrow"] == "play_pause"

    def test_fn1_defaults_right_arrow(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("ansi")
        assert defaults.fn1_defaults["right_arrow"] == "next_track"

    def test_fn1_defaults_up_arrow(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("ansi")
        assert defaults.fn1_defaults["up_arrow"] == "stop"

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

    def test_yoda2_has_matrix(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["a"] == 0x34
        assert yoda2.matrix["spacebar"] == 0x18
        assert yoda2.matrix["grave"] == 0x2E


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
