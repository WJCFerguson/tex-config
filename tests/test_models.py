"""Tests for tex_config.models — Pydantic config schema validation."""

import pytest
import yaml
from pydantic import ValidationError

from tex_config.models import Config, MacroConfig, MacroStep, ProfileConfig


class TestMinimalConfig:
    def test_minimal_config_works(self) -> None:
        cfg = Config(keyboard="shinobi")
        assert cfg.keyboard == "shinobi"
        assert cfg.layout == "ansi"
        assert cfg.profiles == {}
        assert cfg.macros == {}


class TestProfileConfig:
    def test_config_with_layer_overrides(self) -> None:
        cfg = Config(
            keyboard="shinobi",
            profiles={
                "profile_1": ProfileConfig(layers={"normal": {"escape": "capslock"}})
            },
        )
        assert cfg.profiles["profile_1"].layers["normal"]["escape"] == "capslock"

    def test_config_with_fn_keys(self) -> None:
        cfg = Config(
            keyboard="shinobi",
            profiles={"profile_1": ProfileConfig(fn_keys={"fn1": ["left_control"]})},
        )
        assert cfg.profiles["profile_1"].fn_keys["fn1"] == ["left_control"]

    def test_invalid_profile_key_profile0(self) -> None:
        with pytest.raises(ValidationError, match="Invalid profile key"):
            Config(keyboard="shinobi", profiles={"profile0": ProfileConfig()})

    def test_invalid_profile_key_profile4(self) -> None:
        with pytest.raises(ValidationError, match="Invalid profile key"):
            Config(keyboard="shinobi", profiles={"profile4": ProfileConfig()})

    def test_invalid_profile_key_bad(self) -> None:
        with pytest.raises(ValidationError, match="Invalid profile key"):
            Config(keyboard="shinobi", profiles={"bad": ProfileConfig()})

    def test_invalid_layer_name(self) -> None:
        with pytest.raises(ValidationError, match="Invalid layer name"):
            Config(
                keyboard="shinobi",
                profiles={"profile_1": ProfileConfig(layers={"bogus": {"a": "b"}})},
            )

    def test_invalid_fn_layer_name(self) -> None:
        with pytest.raises(ValidationError, match="Invalid FN layer name"):
            Config(
                keyboard="shinobi",
                profiles={"profile_1": ProfileConfig(fn_keys={"normal": ["a"]})},
            )

    def test_fn_keys_max_4(self) -> None:
        with pytest.raises(ValidationError, match="Maximum 4 FN keys"):
            Config(
                keyboard="shinobi",
                profiles={
                    "profile_1": ProfileConfig(
                        fn_keys={"fn1": ["a", "b", "c", "d", "e"]}
                    )
                },
            )


class TestMacroConfig:
    def test_invalid_macro_key_macro_0(self) -> None:
        with pytest.raises(ValidationError, match="Invalid macro key"):
            Config(keyboard="shinobi", macros={"macro_0": MacroConfig(text="hello")})

    def test_invalid_macro_key_macro_13(self) -> None:
        with pytest.raises(ValidationError, match="Invalid macro key"):
            Config(keyboard="shinobi", macros={"macro_13": MacroConfig(text="hello")})

    def test_invalid_macro_key_bad(self) -> None:
        with pytest.raises(ValidationError, match="Invalid macro key"):
            Config(keyboard="shinobi", macros={"bad": MacroConfig(text="hello")})

    def test_macro_text_and_steps_mutually_exclusive(self) -> None:
        with pytest.raises(ValidationError, match="mutually exclusive"):
            MacroConfig(text="hello", steps=[MacroStep(press="a")])

    def test_macro_must_have_text_or_steps(self) -> None:
        with pytest.raises(ValidationError, match="must have either"):
            MacroConfig()

    def test_macro_with_text(self) -> None:
        m = MacroConfig(text="hello")
        assert m.text == "hello"
        assert m.steps is None

    def test_macro_with_steps(self) -> None:
        m = MacroConfig(steps=[MacroStep(press="a"), MacroStep(release="a")])
        assert m.steps is not None
        assert len(m.steps) == 2


class TestMacroStep:
    def test_macro_step_neither_press_nor_release(self) -> None:
        with pytest.raises(ValidationError, match="exactly one of"):
            MacroStep()

    def test_macro_step_both_press_and_release(self) -> None:
        with pytest.raises(ValidationError, match="exactly one of"):
            MacroStep(press="a", release="b")

    def test_default_delay_ms(self) -> None:
        step = MacroStep(press="a")
        assert step.delay_ms == 50


class TestYamlAndSchema:
    def test_config_from_yaml_dict(self) -> None:
        raw = yaml.safe_load(
            """\
keyboard: shinobi
layout: ansi
profiles:
  profile_1:
    layers:
      normal:
        escape: capslock
macros:
  macro_1:
    text: hello
"""
        )
        cfg = Config(**raw)
        assert cfg.keyboard == "shinobi"
        assert cfg.layout == "ansi"
        assert cfg.profiles["profile_1"].layers["normal"]["escape"] == "capslock"
        assert cfg.macros["macro_1"].text == "hello"

    def test_model_json_schema(self) -> None:
        schema = Config.model_json_schema()
        assert isinstance(schema, dict)
        assert schema["type"] == "object"
        assert "keyboard" in schema["properties"]
