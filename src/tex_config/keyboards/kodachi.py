"""TEX Kodachi keyboard model definition.

The Kodachi shares the same electrical matrix as the Yoda2 but has the FN1
activation key at position 6,0 (dedicated fn_key / G12) instead of the Yoda2's
4,0 (right_alt). Verified against program.tex.com.tw/kodachi/.
"""

from tex_config.keyboards import (
    KeyboardModel,
    LayoutDefaults,
    register_keyboard,
)
from tex_config.keyboards.yoda2 import YODA2_MATRIX

_KODACHI_FN1_DEFAULTS: dict[str, str] = {
    "left_arrow": "prev_track",
    "down_arrow": "play_pause",
    "right_arrow": "next_track",
    "up_arrow": "stop",
    "escape": "shinobi_esc_fn",
    "mute": "mute_fn",
    "vol_down": "vol_down_fn",
    "vol_up": "vol_up_fn",
}

_ANSI_DEFAULTS = LayoutDefaults(
    fn_positions={"fn1": [0x30, 0x46]},  # fn_key (G12) + mouse_middle
    fn1_defaults=_KODACHI_FN1_DEFAULTS,
)

KODACHI = KeyboardModel(
    name="kodachi",
    supported_layouts=["ansi"],
    matrix=YODA2_MATRIX,
    available_keys=list(YODA2_MATRIX.keys()),
    _defaults={"ansi": _ANSI_DEFAULTS},
)

register_keyboard(KODACHI)
