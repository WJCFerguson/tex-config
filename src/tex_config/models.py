"""Pydantic models for TEX keyboard configuration files."""

from typing import Self

from pydantic import BaseModel, model_validator

VALID_LAYERS = {"normal", "fn1", "fn2", "fn3"}
VALID_FN_LAYERS = {"fn1", "fn2", "fn3"}


class MacroStep(BaseModel):
    """A single macro step: either a key press or release."""

    press: str | None = None
    release: str | None = None
    delay_ms: int = 50

    @model_validator(mode="after")
    def check_press_or_release(self) -> Self:
        has_press = self.press is not None
        has_release = self.release is not None
        if has_press == has_release:
            raise ValueError(
                "Each macro step must have exactly one of "
                "'press' or 'release', not both or neither"
            )
        return self


class MacroConfig(BaseModel):
    """A macro definition: either text shorthand or explicit steps."""

    text: str | None = None
    delay_ms: int = 50
    steps: list[MacroStep] | None = None

    @model_validator(mode="after")
    def check_text_or_steps(self) -> Self:
        has_text = self.text is not None
        has_steps = self.steps is not None
        if has_text and has_steps:
            raise ValueError("Macro 'text' and 'steps' are mutually exclusive")
        if not has_text and not has_steps:
            raise ValueError("Macro must have either 'text' or 'steps'")
        return self


class ProfileConfig(BaseModel):
    """Configuration overrides for a single profile."""

    layers: dict[str, dict[str, str]] = {}
    fn_keys: dict[str, list[str]] = {}

    @model_validator(mode="after")
    def check_layer_names(self) -> Self:
        for name in self.layers:
            if name not in VALID_LAYERS:
                raise ValueError(
                    f"Invalid layer name {name!r}. "
                    f"Must be one of: {', '.join(sorted(VALID_LAYERS))}"
                )
        for name in self.fn_keys:
            if name not in VALID_FN_LAYERS:
                raise ValueError(
                    f"Invalid FN layer name {name!r}. "
                    f"Must be one of: {', '.join(sorted(VALID_FN_LAYERS))}"
                )
        for name, keys in self.fn_keys.items():
            if len(keys) > 4:
                raise ValueError(
                    f"Maximum 4 FN keys per layer, got {len(keys)} for {name}"
                )
        return self


class Config(BaseModel):
    """Top-level configuration for a TEX keyboard."""

    keyboard: str
    layout: str = "ansi"
    profiles: dict[int, ProfileConfig] = {}
    macros: dict[int, MacroConfig] = {}

    @model_validator(mode="after")
    def check_profile_numbers(self) -> Self:
        for num in self.profiles:
            if num not in (1, 2, 3):
                raise ValueError(f"Profile numbers must be 1, 2, or 3, got {num}")
        return self

    @model_validator(mode="after")
    def check_macro_numbers(self) -> Self:
        for num in self.macros:
            if num < 1 or num > 12:
                raise ValueError(f"Macro numbers must be 1-12, got {num}")
        return self
