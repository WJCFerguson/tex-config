"""Pydantic models for TEX keyboard configuration files."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, Field, model_validator
from pydantic.functional_validators import BeforeValidator

from tex_config.keycode import KEYCODES, MACRO_NAMES

# All valid key names: regular keys + macro targets
_ALL_KEY_NAMES = sorted(KEYCODES.keys()) + sorted(MACRO_NAMES.keys())
_ALL_KEY_SET = set(KEYCODES.keys()) | set(MACRO_NAMES.keys())
# Source keys (what you remap FROM) — only regular keys, not macro targets
_SOURCE_KEY_NAMES = sorted(KEYCODES.keys())
_SOURCE_KEY_SET = set(KEYCODES.keys())


def _coerce_layer_keys(v: object) -> object:
    """Coerce layer dict keys to str — YAML parses bare digit key names as int."""
    if isinstance(v, dict):
        return {
            str(k): (
                {str(ik): iv for ik, iv in inner.items()}
                if isinstance(inner, dict)
                else inner
            )
            for k, inner in v.items()
        }
    return v


# Layer dicts where YAML may produce int keys for digit key names like "1: f1"
CoercedLayerDict = Annotated[
    dict[str, dict[str, str]],
    BeforeValidator(_coerce_layer_keys),
]

LayerName = Literal["normal", "fn1", "fn2", "fn3"]
FnLayerName = Literal["fn1", "fn2", "fn3"]
KeyboardName = Literal["kodachi", "shinobi", "yoda2", "shura"]
LayoutName = Literal["ansi", "iso", "jis"]

# Annotated types that embed enum info into the JSON Schema
KeyName = Annotated[str, Field(json_schema_extra={"enum": _ALL_KEY_NAMES})]
SourceKeyName = Annotated[str, Field(json_schema_extra={"enum": _SOURCE_KEY_NAMES})]


class MacroStep(BaseModel):
    """A single macro step: either a key press or release."""

    press: SourceKeyName | None = None
    release: SourceKeyName | None = None
    delay_ms: Annotated[
        int,
        Field(ge=0, le=10000, description="Delay after this step in ms"),
    ] = 50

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

    text: Annotated[
        str | None,
        Field(description="Type a string (US ANSI). Exclusive with steps."),
    ] = None
    delay_ms: Annotated[
        int,
        Field(ge=0, le=10000, description="Inter-key delay in ms for text"),
    ] = 50
    steps: Annotated[
        list[MacroStep] | None,
        Field(description="Press/release sequence. Exclusive with text."),
    ] = None

    @model_validator(mode="after")
    def check_text_or_steps(self) -> Self:
        has_text = self.text is not None
        has_steps = self.steps is not None
        if has_text and has_steps:
            raise ValueError("Macro 'text' and 'steps' are mutually exclusive")
        if not has_text and not has_steps:
            raise ValueError("Macro must have either 'text' or 'steps'")
        return self


# Reusable sub-schemas for layer key remapping dicts.
# Each key name is listed as an explicit property so the LSP can
# offer autocompletion, while additionalProperties keeps validation.
_KEY_REMAP_SCHEMA: dict[str, object] = {
    "type": "object",
    "properties": {
        k: {"type": "string", "enum": _ALL_KEY_NAMES} for k in _SOURCE_KEY_NAMES
    },
    "additionalProperties": {
        "type": "string",
        "enum": _ALL_KEY_NAMES,
    },
}

_FN_KEYS_ARRAY_SCHEMA: dict[str, object] = {
    "type": "array",
    "items": {"type": "string", "enum": _SOURCE_KEY_NAMES},
    "maxItems": 4,
}


def _layers_schema(schema: dict[str, object]) -> None:
    """Enrich JSON Schema for the layers dict.

    Defines explicit properties for each layer name so that
    the YAML Language Server offers autocompletion for them.
    """
    layer_names = ["normal", "fn1", "fn2", "fn3"]
    schema["properties"] = {name: _KEY_REMAP_SCHEMA for name in layer_names}
    schema["additionalProperties"] = False


def _fn_keys_schema(schema: dict[str, object]) -> None:
    """Enrich JSON Schema for the fn_keys dict."""
    fn_layer_names = ["fn1", "fn2", "fn3"]
    schema["properties"] = {name: _FN_KEYS_ARRAY_SCHEMA for name in fn_layer_names}
    schema["additionalProperties"] = False


class ProfileConfig(BaseModel):
    """Configuration overrides for a single profile."""

    layers: Annotated[
        CoercedLayerDict,
        Field(
            default={},
            description="Key remappings per layer.",
            json_schema_extra=_layers_schema,
        ),
    ] = {}
    fn_keys: Annotated[
        dict[str, list[str]],
        Field(
            default={},
            description="Physical keys that activate each FN layer (max 4 per layer).",
            json_schema_extra=_fn_keys_schema,
        ),
    ] = {}

    @model_validator(mode="after")
    def check_layer_names(self) -> Self:
        valid_layers = {"normal", "fn1", "fn2", "fn3"}
        valid_fn = {"fn1", "fn2", "fn3"}
        for name in self.layers:
            if name not in valid_layers:
                raise ValueError(
                    f"Invalid layer name {name!r}. "
                    f"Must be one of: {', '.join(sorted(valid_layers))}"
                )
        for name in self.fn_keys:
            if name not in valid_fn:
                raise ValueError(
                    f"Invalid FN layer name {name!r}. "
                    f"Must be one of: {', '.join(sorted(valid_fn))}"
                )
        for name, keys in self.fn_keys.items():
            if len(keys) > 4:
                raise ValueError(
                    f"Maximum 4 FN keys per layer, got {len(keys)} for {name}"
                )
        for layer_name, remaps in self.layers.items():
            for source, target in remaps.items():
                if source not in _SOURCE_KEY_SET:
                    raise ValueError(
                        f"Unknown source key {source!r} in layer {layer_name!r}"
                    )
                if target not in _ALL_KEY_SET:
                    raise ValueError(
                        f"Unknown target key {target!r} in layer {layer_name!r}"
                    )
        for _fn_name, fn_key_list in self.fn_keys.items():
            for key in fn_key_list:
                if key not in _SOURCE_KEY_SET:
                    raise ValueError(f"Unknown FN key {key!r} in {_fn_name!r}")
        return self


_VALID_PROFILE_KEYS = {"profile_1", "profile_2", "profile_3"}
_VALID_MACRO_KEYS = {f"macro_{n}" for n in range(1, 13)}


def _profiles_schema(schema: dict[str, object]) -> None:
    """Add explicit properties for profile keys (profile_1-profile_3).

    Copies the existing additionalProperties ref so that the LSP
    can offer profile_1, profile_2, profile_3 as completions.
    """
    ap = schema.get("additionalProperties", {})
    schema["properties"] = {f"profile_{n}": ap for n in range(1, 4)}
    schema["additionalProperties"] = False


def _macros_schema(schema: dict[str, object]) -> None:
    """Add explicit properties for macro keys (macro_1-macro_12)."""
    ap = schema.get("additionalProperties", {})
    schema["properties"] = {f"macro_{n}": ap for n in range(1, 13)}
    schema["additionalProperties"] = False


class Config(BaseModel):
    """Top-level configuration for a TEX keyboard."""

    keyboard: Annotated[KeyboardName, Field(description="Keyboard model")]
    layout: Annotated[LayoutName, Field(description="Physical layout")] = "ansi"
    profiles: Annotated[
        dict[str, ProfileConfig],
        Field(
            default={},
            description="Per-profile config (profile_1-profile_3). Omitted = defaults.",
            json_schema_extra=_profiles_schema,
        ),
    ] = {}
    macros: Annotated[
        dict[str, MacroConfig],
        Field(
            default={},
            description="Macro definitions (macro_1-macro_12).",
            json_schema_extra=_macros_schema,
        ),
    ] = {}

    @model_validator(mode="after")
    def check_profile_keys(self) -> Self:
        for key in self.profiles:
            if key not in _VALID_PROFILE_KEYS:
                raise ValueError(
                    f"Invalid profile key {key!r}. "
                    f"Must be one of: profile_1, profile_2, profile_3"
                )
        return self

    @model_validator(mode="after")
    def check_macro_keys(self) -> Self:
        for key in self.macros:
            if key not in _VALID_MACRO_KEYS:
                raise ValueError(
                    f"Invalid macro key {key!r}. "
                    f"Must be one of: macro_1 through macro_12"
                )
        return self
