"""Tests for the config resolver."""

import pytest

import tex_config.keyboards.shinobi  # noqa: F401
from tex_config.keycode import name_to_code
from tex_config.models import Config, MacroConfig, MacroStep, ProfileConfig
from tex_config.resolver import (
    ResolvedMacroBinding,
    ResolvedMacroStep,
    resolve,
)


def _empty_config() -> Config:
    return Config(keyboard="shinobi", layout="ansi")


class TestResolveEmptyConfig:
    """resolve() with an empty config produces 3 profiles."""

    def test_returns_three_profiles(self) -> None:
        result = resolve(_empty_config())
        assert len(result.profiles) == 3

    def test_profiles_have_empty_key_changes(self) -> None:
        result = resolve(_empty_config())
        for rp in result.profiles:
            assert rp.key_changes == {}

    def test_empty_macros(self) -> None:
        result = resolve(_empty_config())
        assert result.macros == {}


class TestDefaultFnPositions:
    """Empty config should populate default FN positions per profile."""

    def test_profile1_default_fn1(self) -> None:
        result = resolve(_empty_config())
        assert result.profiles[0].fn_positions["fn1"] == [0x30, 0x46]

    def test_profile2_default_fn1(self) -> None:
        result = resolve(_empty_config())
        assert result.profiles[1].fn_positions["fn1"] == [0x30, 0x46]

    def test_profile3_default_fn1(self) -> None:
        result = resolve(_empty_config())
        assert result.profiles[2].fn_positions["fn1"] == [0x30, 0x46]

    def test_all_profiles_same_default_fn1(self) -> None:
        result = resolve(_empty_config())
        p1_fn1 = result.profiles[0].fn_positions["fn1"]
        p2_fn1 = result.profiles[1].fn_positions["fn1"]
        p3_fn1 = result.profiles[2].fn_positions["fn1"]
        assert p1_fn1 == p2_fn1 == p3_fn1


class TestKeyRemap:
    """Key remaps resolve to correct keycodes and layer indices."""

    def test_capslock_to_left_control_normal(self) -> None:
        cfg = Config(
            keyboard="shinobi",
            layout="ansi",
            profiles={
                "profile_1": ProfileConfig(
                    layers={"normal": {"capslock": "left_control"}}
                )
            },
        )
        result = resolve(cfg)
        # capslock=0x39, left_control=0xE0, normal layer=0
        assert result.profiles[0].key_changes[(0x39, 0)] == 0xE0

    def test_escape_to_grave_fn1(self) -> None:
        cfg = Config(
            keyboard="shinobi",
            layout="ansi",
            profiles={"profile_1": ProfileConfig(layers={"fn1": {"escape": "grave"}})},
        )
        result = resolve(cfg)
        # escape=0x29, grave=0x35, fn1 layer=1
        assert result.profiles[0].key_changes[(0x29, 1)] == 0x35


class TestFnKeysOverride:
    """Specifying fn_keys replaces default positions."""

    def test_override_fn1_positions(self) -> None:
        cfg = Config(
            keyboard="shinobi",
            layout="ansi",
            profiles={
                "profile_1": ProfileConfig(
                    fn_keys={"fn1": ["capslock", "right_control"]}
                )
            },
        )
        result = resolve(cfg)
        # Should use matrix positions, not defaults
        expected = [0x2C, 0x38]  # capslock=0x2C, right_control=0x38
        assert result.profiles[0].fn_positions["fn1"] == expected


class TestMacroTextExpansion:
    """Macro text expansion generates correct press/release sequences."""

    def test_hi_expansion(self) -> None:
        cfg = Config(
            keyboard="shinobi",
            layout="ansi",
            macros={
                "macro_1": MacroConfig(text="Hi"),
            },
        )
        result = resolve(cfg)
        steps = result.macros[0]  # macro_1 -> index 0

        shift = name_to_code("left_shift")
        h = name_to_code("h")
        i = name_to_code("i")

        assert steps == [
            # 'H' — shifted
            ResolvedMacroStep(keycode=shift, press=True, delay_ms=50),
            ResolvedMacroStep(keycode=h, press=True, delay_ms=50),
            ResolvedMacroStep(keycode=h, press=False, delay_ms=50),
            ResolvedMacroStep(keycode=shift, press=False, delay_ms=50),
            # 'i' — unshifted
            ResolvedMacroStep(keycode=i, press=True, delay_ms=50),
            ResolvedMacroStep(keycode=i, press=False, delay_ms=50),
        ]

    def test_custom_delay(self) -> None:
        cfg = Config(
            keyboard="shinobi",
            layout="ansi",
            macros={
                "macro_2": MacroConfig(text="a", delay_ms=100),
            },
        )
        result = resolve(cfg)
        steps = result.macros[1]  # macro_2 -> index 1
        assert all(s.delay_ms == 100 for s in steps)

    def test_unsupported_char_raises(self) -> None:
        cfg = Config(
            keyboard="shinobi",
            layout="ansi",
            macros={
                "macro_1": MacroConfig(text="\x00"),
            },
        )
        with pytest.raises(ValueError, match="unmappable character"):
            resolve(cfg)


class TestMacroExplicitSteps:
    """Explicit macro steps resolve to correct keycodes."""

    def test_press_and_release(self) -> None:
        cfg = Config(
            keyboard="shinobi",
            layout="ansi",
            macros={
                "macro_1": MacroConfig(
                    steps=[
                        MacroStep(press="left_control", delay_ms=10),
                        MacroStep(press="c", delay_ms=10),
                        MacroStep(release="c", delay_ms=10),
                        MacroStep(release="left_control", delay_ms=10),
                    ]
                ),
            },
        )
        result = resolve(cfg)
        steps = result.macros[0]
        ctrl = name_to_code("left_control")
        c = name_to_code("c")
        assert steps == [
            ResolvedMacroStep(keycode=ctrl, press=True, delay_ms=10),
            ResolvedMacroStep(keycode=c, press=True, delay_ms=10),
            ResolvedMacroStep(keycode=c, press=False, delay_ms=10),
            ResolvedMacroStep(keycode=ctrl, press=False, delay_ms=10),
        ]


class TestMacroKeyBinding:
    """Keys can be bound to macros using macro_N target names."""

    def test_macro_binding_on_normal_layer(self) -> None:
        cfg = Config(
            keyboard="shinobi",
            layout="ansi",
            profiles={
                "profile_1": ProfileConfig(layers={"normal": {"s": "macro_1"}}),
            },
            macros={"macro_1": MacroConfig(text="a")},
        )
        result = resolve(cfg)
        p1 = result.profiles[0]
        # Should NOT be in key_changes
        assert (0x16, 0) not in p1.key_changes
        # Should be in macro_bindings
        assert len(p1.macro_bindings) == 1
        assert p1.macro_bindings[0] == ResolvedMacroBinding(
            source_keycode=0x16, layer_index=0, macro_index=0
        )

    def test_macro_binding_on_fn1_layer(self) -> None:
        cfg = Config(
            keyboard="shinobi",
            layout="ansi",
            profiles={
                "profile_1": ProfileConfig(layers={"fn1": {"d": "macro_2"}}),
            },
            macros={"macro_2": MacroConfig(text="b")},
        )
        result = resolve(cfg)
        p1 = result.profiles[0]
        assert p1.macro_bindings[0] == ResolvedMacroBinding(
            source_keycode=0x07, layer_index=1, macro_index=1
        )


class TestUnspecifiedProfiles:
    """Profiles 2 and 3 get empty key_changes but have default fn_positions."""

    def test_unspecified_profiles_have_defaults(self) -> None:
        cfg = Config(
            keyboard="shinobi",
            layout="ansi",
            profiles={
                "profile_1": ProfileConfig(
                    layers={"normal": {"capslock": "left_control"}}
                )
            },
        )
        result = resolve(cfg)
        # Profile 2 (index 1) and 3 (index 2) have no key changes
        assert result.profiles[1].key_changes == {}
        assert result.profiles[2].key_changes == {}
        # But they have default fn positions
        assert "fn1" in result.profiles[1].fn_positions
        assert "fn1" in result.profiles[2].fn_positions
