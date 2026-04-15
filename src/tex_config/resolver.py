"""Config resolver: merges user overrides with keyboard defaults."""

from dataclasses import dataclass, field

from tex_config.keyboards import KEYBOARDS
from tex_config.keycode import char_to_key, is_macro_target, macro_index, name_to_code
from tex_config.models import Config, MacroConfig

LAYER_INDEX = {"normal": 0, "fn1": 1, "fn2": 2, "fn3": 3}


@dataclass(frozen=True)
class ResolvedMacroStep:
    keycode: int
    press: bool  # True=press (0x3c), False=release (0x5c)
    delay_ms: int


@dataclass(frozen=True)
class ResolvedMacroBinding:
    """A key bound to a macro instead of a regular keycode."""

    source_keycode: int
    layer_index: int
    macro_index: int  # 0-based


@dataclass
class ResolvedProfile:
    # {(source_keycode, layer_index): target_keycode}
    key_changes: dict[tuple[int, int], int] = field(default_factory=dict)
    # {"fn1": [matrix_pos_byte, ...]}
    fn_positions: dict[str, list[int]] = field(default_factory=dict)
    # Macro key bindings
    macro_bindings: list[ResolvedMacroBinding] = field(default_factory=list)


@dataclass
class ResolvedConfig:
    profiles: list[ResolvedProfile] = field(default_factory=list)
    # macros indexed 0-11, each is a list of ResolvedMacroStep
    macros: dict[int, list[ResolvedMacroStep]] = field(default_factory=dict)


def _expand_macro_text(text: str, delay_ms: int) -> list[ResolvedMacroStep]:
    steps: list[ResolvedMacroStep] = []
    for char in text:
        key_name, needs_shift = char_to_key(char)
        keycode = name_to_code(key_name)
        if needs_shift:
            shift_code = name_to_code("left_shift")
            steps.append(
                ResolvedMacroStep(
                    keycode=shift_code,
                    press=True,
                    delay_ms=delay_ms,
                )
            )
            steps.append(
                ResolvedMacroStep(
                    keycode=keycode,
                    press=True,
                    delay_ms=delay_ms,
                )
            )
            steps.append(
                ResolvedMacroStep(
                    keycode=keycode,
                    press=False,
                    delay_ms=delay_ms,
                )
            )
            steps.append(
                ResolvedMacroStep(
                    keycode=shift_code,
                    press=False,
                    delay_ms=delay_ms,
                )
            )
        else:
            steps.append(
                ResolvedMacroStep(
                    keycode=keycode,
                    press=True,
                    delay_ms=delay_ms,
                )
            )
            steps.append(
                ResolvedMacroStep(
                    keycode=keycode,
                    press=False,
                    delay_ms=delay_ms,
                )
            )
    return steps


def _resolve_macro(macro: MacroConfig) -> list[ResolvedMacroStep]:
    if macro.text is not None:
        return _expand_macro_text(macro.text, macro.delay_ms)
    assert macro.steps is not None
    steps: list[ResolvedMacroStep] = []
    for step in macro.steps:
        if step.press is not None:
            steps.append(
                ResolvedMacroStep(
                    keycode=name_to_code(step.press), press=True, delay_ms=step.delay_ms
                )
            )
        else:
            assert step.release is not None
            steps.append(
                ResolvedMacroStep(
                    keycode=name_to_code(step.release),
                    press=False,
                    delay_ms=step.delay_ms,
                )
            )
    return steps


def resolve(config: Config) -> ResolvedConfig:
    model = KEYBOARDS[config.keyboard]
    defaults = model.get_defaults(config.layout)
    resolved = ResolvedConfig()

    for profile_num in range(1, 4):
        profile_config = config.profiles.get(f"profile_{profile_num}")
        rp = ResolvedProfile()

        if profile_config is not None:
            for layer_name, remaps in profile_config.layers.items():
                layer_idx = LAYER_INDEX[layer_name]
                for source_name, target_name in remaps.items():
                    default_name = defaults.key_assignments.get(
                        (source_name, layer_name), source_name
                    )
                    src = name_to_code(default_name)
                    if is_macro_target(target_name):
                        rp.macro_bindings.append(
                            ResolvedMacroBinding(
                                source_keycode=src,
                                layer_index=layer_idx,
                                macro_index=macro_index(target_name),
                            )
                        )
                    else:
                        tgt = name_to_code(target_name)
                        rp.key_changes[(src, layer_idx)] = tgt
            for fn_name, key_names in profile_config.fn_keys.items():
                rp.fn_positions[fn_name] = [model.matrix[k] for k in key_names]

        # Apply default FN positions for layers not overridden
        for fn_name, default_positions in defaults.fn_positions.items():
            if fn_name not in rp.fn_positions:
                rp.fn_positions[fn_name] = list(default_positions)

        resolved.profiles.append(rp)

    for macro_key, macro_config in config.macros.items():
        macro_idx = int(macro_key.split("_")[1]) - 1
        resolved.macros[macro_idx] = _resolve_macro(macro_config)

    return resolved
