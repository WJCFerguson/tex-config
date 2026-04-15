"""Keyboard model definitions and registry."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class LayoutDefaults:
    """Default configuration for a specific keyboard layout (e.g., ANSI).

    key_assignments: non-identity key mappings in default config
        {(key_name, layer_name): target_key_name}
    fn_positions: default FN key matrix positions
        {"fn1": [pos1, pos2], ...}
    fn1_defaults: factory FN1 layer bindings {source_name: target_name}
    """

    key_assignments: dict[tuple[str, str], str] = field(default_factory=dict)
    fn_positions: dict[str, list[int]] = field(default_factory=dict)
    fn1_defaults: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class KeyboardModel:
    """Hardware keyboard model definition."""

    name: str
    supported_layouts: list[str]
    matrix: dict[str, int]  # key_name -> col*8+row
    available_keys: list[str]
    _defaults: dict[str, LayoutDefaults] = field(default_factory=dict, repr=False)

    def get_defaults(self, layout: str) -> LayoutDefaults:
        if layout not in self.supported_layouts:
            raise KeyError(f"{self.name} does not support layout {layout!r}")
        return self._defaults.get(layout, LayoutDefaults())


KEYBOARDS: dict[str, KeyboardModel] = {}


def register_keyboard(model: KeyboardModel) -> None:
    KEYBOARDS[model.name] = model


# Import keyboard modules to trigger registration
from tex_config.keyboards import kodachi as _kodachi  # noqa: E402, F401
from tex_config.keyboards import shinobi as _shinobi  # noqa: E402, F401
from tex_config.keyboards import shura as _shura  # noqa: E402, F401
from tex_config.keyboards import yoda2 as _yoda2  # noqa: E402, F401
