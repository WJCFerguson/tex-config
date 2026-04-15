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
        self, shinobi: KeyboardModel,
    ) -> None:
        defaults = shinobi.get_defaults("ansi")
        assert isinstance(defaults, LayoutDefaults)

    def test_get_defaults_ansi_has_fn_positions(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("ansi")
        assert defaults.fn_positions

    def test_fn1_positions_profile1_has_two_entries(
        self, shinobi: KeyboardModel,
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
