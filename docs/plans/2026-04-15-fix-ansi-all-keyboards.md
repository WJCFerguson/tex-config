# Fix ANSI Keyboard Definitions for All 4 Keyboards

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Correct matrix positions, FN positions, and FN defaults for Yoda2 and Shura, and add the missing Kodachi keyboard — all verified against the official TEX web configurators.

**Architecture:** Each keyboard module defines a matrix (key name → col*8+row position), ANSI layout defaults (FN positions + FN1 layer bindings), and registers itself. The Kodachi shares the same matrix as the corrected Yoda2 but differs in FN1 activation positions. Ground truth is the TEX configurator profile 2 ANSI data (non-swapped, non-customized).

**Tech Stack:** Python 3.14, pytest, pydantic

---

### Task 1: Fix Yoda2 Matrix and Defaults

**Files:**
- Modify: `src/tex_config/keyboards/yoda2.py`
- Modify: `tests/test_keyboards.py`

The Yoda2 matrix is missing ~30 keys (F-row, nav cluster, media) and has wrong bottom-row positions. FN1 positions and defaults are also wrong.

- [ ] **Step 1: Update the Yoda2 keyboard test expectations**

Replace the `TestYoda2Model` class in `tests/test_keyboards.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_keyboards.py::TestYoda2Model -v`
Expected: Multiple FAIL — wrong positions, missing keys, wrong FN defaults

- [ ] **Step 3: Rewrite yoda2.py with correct matrix and defaults**

Replace the entire content of `src/tex_config/keyboards/yoda2.py`:

```python
"""TEX Yoda2 keyboard model definition."""

from tex_config.keyboards import (
    KeyboardModel,
    LayoutDefaults,
    register_keyboard,
)

YODA2_MATRIX: dict[str, int] = {
    # Row 0 - bottom row (left to right: fn_key, l_ctrl, l_win, l_alt, space, r_alt, app, r_ctrl)
    "left_control": 0x00,  # colRow "0,0"
    "left_win": 0x08,  # colRow "1,0"
    "left_alt": 0x10,  # colRow "2,0"
    "spacebar": 0x18,  # colRow "3,0"
    "right_alt": 0x20,  # colRow "4,0"
    "application": 0x28,  # colRow "5,0"
    "fn_key": 0x30,  # colRow "6,0" — dedicated TEX FN key (G12)
    "right_control": 0x38,  # colRow "7,0"
    # Row 1
    "b": 0x01,  # colRow "0,1"
    "n": 0x09,  # colRow "1,1"
    "m": 0x11,  # colRow "2,1"
    "comma": 0x19,  # colRow "3,1"
    "dot": 0x21,  # colRow "4,1"
    "slash": 0x29,  # colRow "5,1"
    "right_shift": 0x31,  # colRow "6,1"
    # Row 2
    "apostrophe": 0x02,  # colRow "0,2"
    "enter": 0x0A,  # colRow "1,2"
    "left_shift": 0x12,  # colRow "2,2"
    "z": 0x22,  # colRow "4,2"
    "x": 0x2A,  # colRow "5,2"
    "c": 0x32,  # colRow "6,2"
    "v": 0x3A,  # colRow "7,2"
    # Row 3
    "d": 0x03,  # colRow "0,3"
    "f": 0x0B,  # colRow "1,3"
    "g": 0x13,  # colRow "2,3"
    "h": 0x1B,  # colRow "3,3"
    "j": 0x23,  # colRow "4,3"
    "k": 0x2B,  # colRow "5,3"
    "l": 0x33,  # colRow "6,3"
    "semicolon": 0x3B,  # colRow "7,3"
    # Row 4
    "o": 0x04,  # colRow "0,4"
    "p": 0x0C,  # colRow "1,4"
    "left_bracket": 0x14,  # colRow "2,4"
    "right_bracket": 0x1C,  # colRow "3,4"
    "backslash": 0x24,  # colRow "4,4"
    "capslock": 0x2C,  # colRow "5,4"
    "a": 0x34,  # colRow "6,4"
    "s": 0x3C,  # colRow "7,4"
    # Row 5
    "q": 0x05,  # colRow "0,5"
    "w": 0x0D,  # colRow "1,5"
    "e": 0x15,  # colRow "2,5"
    "r": 0x1D,  # colRow "3,5"
    "t": 0x25,  # colRow "4,5"
    "y": 0x2D,  # colRow "5,5"
    "u": 0x35,  # colRow "6,5"
    "i": 0x3D,  # colRow "7,5"
    # Row 6
    "8": 0x06,  # colRow "0,6"
    "9": 0x0E,  # colRow "1,6"
    "0": 0x16,  # colRow "2,6"
    "minus": 0x1E,  # colRow "3,6"
    "equal": 0x26,  # colRow "4,6"
    "split_backspace": 0x2E,  # colRow "5,6" (DIY split backspace, disabled by default)
    "backspace": 0x36,  # colRow "6,6"
    "tab": 0x3E,  # colRow "7,6"
    # Row 7
    "grave": 0x07,  # colRow "0,7"
    "1": 0x0F,  # colRow "1,7"
    "2": 0x17,  # colRow "2,7"
    "3": 0x1F,  # colRow "3,7"
    "4": 0x27,  # colRow "4,7"
    "5": 0x2F,  # colRow "5,7"
    "6": 0x37,  # colRow "6,7"
    "7": 0x3F,  # colRow "7,7"
    # Column 8 — F-row left + escape + mouse buttons
    "f4": 0x40,  # colRow "8,0"
    "f3": 0x41,  # colRow "8,1"
    "f2": 0x42,  # colRow "8,2"
    "f1": 0x43,  # colRow "8,3"
    "escape": 0x44,  # colRow "8,4"
    "mouse_left": 0x45,  # colRow "8,5" (G9)
    "mouse_middle": 0x46,  # colRow "8,6" (G10)
    "mouse_right": 0x47,  # colRow "8,7" (G11)
    # Column 9 — F-row mid
    "f6": 0x4E,  # colRow "9,6"
    "f5": 0x4F,  # colRow "9,7"
    # Column 10 — F-row right + nav
    "page_down": 0x50,  # colRow "10,0"
    "end": 0x51,  # colRow "10,1"
    "delete": 0x52,  # colRow "10,2"
    "f11": 0x53,  # colRow "10,3"
    "f10": 0x54,  # colRow "10,4"
    "f9": 0x55,  # colRow "10,5"
    "f8": 0x56,  # colRow "10,6"
    "f7": 0x57,  # colRow "10,7"
    # Column 11 — arrows + nav cluster
    "right_arrow": 0x58,  # colRow "11,0"
    "down_arrow": 0x59,  # colRow "11,1"
    "left_arrow": 0x5A,  # colRow "11,2"
    "page_up": 0x5B,  # colRow "11,3"
    "home": 0x5C,  # colRow "11,4"
    "insert": 0x5D,  # colRow "11,5"
    "pause": 0x5E,  # colRow "11,6"
    "scroll_lock": 0x5F,  # colRow "11,7"
    # Column 12 — cursor cluster + media (no 12,3 — Yoda2 has no physical F12 key)
    "web_forward": 0x60,  # colRow "12,0"
    "up_arrow": 0x61,  # colRow "12,1"
    "web_back": 0x62,  # colRow "12,2"
    "print_screen": 0x64,  # colRow "12,4"
    "mute": 0x65,  # colRow "12,5"
    "vol_down": 0x66,  # colRow "12,6"
    "vol_up": 0x67,  # colRow "12,7"
}

_YODA2_FN1_DEFAULTS: dict[str, str] = {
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
    fn_positions={"fn1": [0x20, 0x46]},  # right_alt + mouse_middle
    fn1_defaults=_YODA2_FN1_DEFAULTS,
)

YODA2 = KeyboardModel(
    name="yoda2",
    supported_layouts=["ansi"],
    matrix=YODA2_MATRIX,
    available_keys=list(YODA2_MATRIX.keys()),
    _defaults={"ansi": _ANSI_DEFAULTS},
)

register_keyboard(YODA2)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_keyboards.py::TestYoda2Model -v`
Expected: All PASS

- [ ] **Step 5: Run full test suite**

Run: `uv run pytest -v --tb=short`
Expected: All PASS

- [ ] **Step 6: Commit**

```bash
git add src/tex_config/keyboards/yoda2.py tests/test_keyboards.py
git commit -m "fix: correct Yoda2 matrix, FN positions, and FN defaults from configurator"
```

---

### Task 2: Fix Shura Matrix and Defaults

**Files:**
- Modify: `src/tex_config/keyboards/shura.py`
- Modify: `tests/test_keyboards.py`

The Shura has wrong bottom-row positions, wrong arrow key positions, missing mouse buttons, wrong FN1 position, and incomplete FN1 defaults.

- [ ] **Step 1: Update the Shura keyboard test expectations**

Replace the `TestShuraModel` class in `tests/test_keyboards.py`:

```python
class TestShuraModel:
    @pytest.fixture()
    def shura(self) -> KeyboardModel:
        return KEYBOARDS["shura"]

    def test_shura_registered(self) -> None:
        assert "shura" in KEYBOARDS

    def test_shura_supported_layouts(self, shura: KeyboardModel) -> None:
        assert shura.supported_layouts == ["ansi"]

    # Bottom row corrections
    def test_matrix_spacebar(self, shura: KeyboardModel) -> None:
        assert shura.matrix["spacebar"] == 0x20  # colRow "4,0"

    def test_matrix_right_alt(self, shura: KeyboardModel) -> None:
        assert shura.matrix["right_alt"] == 0x30  # colRow "6,0"

    def test_matrix_right_win(self, shura: KeyboardModel) -> None:
        assert shura.matrix["right_win"] == 0x38  # colRow "7,0"

    def test_matrix_right_control(self, shura: KeyboardModel) -> None:
        assert shura.matrix["right_control"] == 0x40  # colRow "8,0"

    # Arrow key corrections
    def test_matrix_left_arrow(self, shura: KeyboardModel) -> None:
        assert shura.matrix["left_arrow"] == 0x4A  # colRow "9,2"

    def test_matrix_down_arrow(self, shura: KeyboardModel) -> None:
        assert shura.matrix["down_arrow"] == 0x4B  # colRow "9,3"

    def test_matrix_right_arrow(self, shura: KeyboardModel) -> None:
        assert shura.matrix["right_arrow"] == 0x49  # colRow "9,1"

    def test_matrix_up_arrow(self, shura: KeyboardModel) -> None:
        assert shura.matrix["up_arrow"] == 0x4C  # colRow "9,4"

    # Mouse buttons (now present)
    def test_matrix_mouse_left(self, shura: KeyboardModel) -> None:
        assert shura.matrix["mouse_left"] == 0x47  # colRow "8,7"

    def test_matrix_mouse_middle(self, shura: KeyboardModel) -> None:
        assert shura.matrix["mouse_middle"] == 0x46  # colRow "8,6"

    def test_matrix_mouse_right(self, shura: KeyboardModel) -> None:
        assert shura.matrix["mouse_right"] == 0x45  # colRow "8,5"

    # FN1 position — capslock + mouse_middle
    def test_fn1_positions(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn_positions["fn1"] == [0x2C, 0x46]

    # FN1 defaults
    def test_fn1_default_escape_to_grave(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn1_defaults["escape"] == "grave"

    def test_fn1_default_1_to_f1(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn1_defaults["1"] == "f1"

    def test_fn1_default_tab_to_capslock(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn1_defaults["tab"] == "capslock"

    def test_fn1_default_backspace_to_delete(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn1_defaults["backspace"] == "delete"

    def test_fn1_default_left_arrow_to_home(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn1_defaults["left_arrow"] == "home"

    def test_fn1_default_up_arrow_to_page_up(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("ansi")
        assert defaults.fn1_defaults["up_arrow"] == "page_up"

    def test_matrix_key_count(self, shura: KeyboardModel) -> None:
        assert len(shura.matrix) == 69
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_keyboards.py::TestShuraModel -v`
Expected: Multiple FAIL — wrong positions, missing keys, wrong FN defaults

- [ ] **Step 3: Rewrite shura.py with correct matrix and defaults**

Replace the entire content of `src/tex_config/keyboards/shura.py`:

```python
"""TEX Shura keyboard model definition."""

from tex_config.keyboards import (
    KeyboardModel,
    LayoutDefaults,
    register_keyboard,
)

SHURA_MATRIX: dict[str, int] = {
    # Row 0 - bottom row (left to right: l_ctrl, l_win, l_alt, [gap], space, [gap], r_alt, r_win, r_ctrl)
    "left_control": 0x00,  # colRow "0,0"
    "left_win": 0x08,  # colRow "1,0"
    "left_alt": 0x10,  # colRow "2,0"
    "spacebar": 0x20,  # colRow "4,0"
    "right_alt": 0x30,  # colRow "6,0"
    "right_win": 0x38,  # colRow "7,0"
    "right_control": 0x40,  # colRow "8,0"
    # Row 1
    "b": 0x01,  # colRow "0,1"
    "n": 0x09,  # colRow "1,1"
    "m": 0x11,  # colRow "2,1"
    "comma": 0x19,  # colRow "3,1"
    "dot": 0x21,  # colRow "4,1"
    "slash": 0x29,  # colRow "5,1"
    "right_shift": 0x31,  # colRow "6,1"
    # Row 2
    "apostrophe": 0x02,  # colRow "0,2"
    "enter": 0x0A,  # colRow "1,2"
    "left_shift": 0x12,  # colRow "2,2"
    "z": 0x22,  # colRow "4,2"
    "x": 0x2A,  # colRow "5,2"
    "c": 0x32,  # colRow "6,2"
    "v": 0x3A,  # colRow "7,2"
    # Row 3
    "d": 0x03,  # colRow "0,3"
    "f": 0x0B,  # colRow "1,3"
    "g": 0x13,  # colRow "2,3"
    "h": 0x1B,  # colRow "3,3"
    "j": 0x23,  # colRow "4,3"
    "k": 0x2B,  # colRow "5,3"
    "l": 0x33,  # colRow "6,3"
    "semicolon": 0x3B,  # colRow "7,3"
    # Row 4
    "o": 0x04,  # colRow "0,4"
    "p": 0x0C,  # colRow "1,4"
    "left_bracket": 0x14,  # colRow "2,4"
    "right_bracket": 0x1C,  # colRow "3,4"
    "backslash": 0x24,  # colRow "4,4"
    "capslock": 0x2C,  # colRow "5,4" — doubles as FN1 key on Shura
    "a": 0x34,  # colRow "6,4"
    "s": 0x3C,  # colRow "7,4"
    # Row 5
    "q": 0x05,  # colRow "0,5"
    "w": 0x0D,  # colRow "1,5"
    "e": 0x15,  # colRow "2,5"
    "r": 0x1D,  # colRow "3,5"
    "t": 0x25,  # colRow "4,5"
    "y": 0x2D,  # colRow "5,5"
    "u": 0x35,  # colRow "6,5"
    "i": 0x3D,  # colRow "7,5"
    # Row 6
    "8": 0x06,  # colRow "0,6"
    "9": 0x0E,  # colRow "1,6"
    "0": 0x16,  # colRow "2,6"
    "minus": 0x1E,  # colRow "3,6"
    "equal": 0x26,  # colRow "4,6"
    "backspace": 0x36,  # colRow "6,6"
    "tab": 0x3E,  # colRow "7,6"
    # Row 7
    "escape": 0x07,  # colRow "0,7" — no separate escape, top-left of number row
    "1": 0x0F,  # colRow "1,7"
    "2": 0x17,  # colRow "2,7"
    "3": 0x1F,  # colRow "3,7"
    "4": 0x27,  # colRow "4,7"
    "5": 0x2F,  # colRow "5,7"
    "6": 0x37,  # colRow "6,7"
    "7": 0x3F,  # colRow "7,7"
    # Extended — escape position + mouse buttons
    "mouse_right": 0x45,  # colRow "8,5"
    "mouse_middle": 0x46,  # colRow "8,6"
    "mouse_left": 0x47,  # colRow "8,7"
    # Extended — arrow keys + nav
    "right_arrow": 0x49,  # colRow "9,1"
    "left_arrow": 0x4A,  # colRow "9,2"
    "down_arrow": 0x4B,  # colRow "9,3"
    "up_arrow": 0x4C,  # colRow "9,4"
    "page_down": 0x4E,  # colRow "9,6"
    "page_up": 0x4F,  # colRow "9,7"
}

_SHURA_FN1_DEFAULTS: dict[str, str] = {
    # Number row → F-keys
    "escape": "grave",
    "1": "f1",
    "2": "f2",
    "3": "f3",
    "4": "f4",
    "5": "f5",
    "6": "f6",
    "7": "f7",
    "8": "f8",
    "9": "f9",
    "0": "f10",
    "minus": "f11",
    "equal": "f12",
    "backspace": "delete",
    # Tab row
    "tab": "capslock",
    "q": "mute",
    "w": "vol_down",
    "e": "vol_up",
    "u": "print_screen",
    "i": "insert",
    # Arrow cluster
    "left_arrow": "home",
    "down_arrow": "page_down",
    "right_arrow": "end",
    "up_arrow": "page_up",
}

_ANSI_DEFAULTS = LayoutDefaults(
    fn_positions={"fn1": [0x2C, 0x46]},  # capslock + mouse_middle
    fn1_defaults=_SHURA_FN1_DEFAULTS,
)

SHURA = KeyboardModel(
    name="shura",
    supported_layouts=["ansi"],
    matrix=SHURA_MATRIX,
    available_keys=list(SHURA_MATRIX.keys()),
    _defaults={"ansi": _ANSI_DEFAULTS},
)

register_keyboard(SHURA)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_keyboards.py::TestShuraModel -v`
Expected: All PASS

- [ ] **Step 5: Run full test suite**

Run: `uv run pytest -v --tb=short`
Expected: All PASS (the old Shura tests that asserted wrong values are now replaced)

- [ ] **Step 6: Commit**

```bash
git add src/tex_config/keyboards/shura.py tests/test_keyboards.py
git commit -m "fix: correct Shura matrix, FN positions, and FN defaults from configurator"
```

---

### Task 3: Add Kodachi Keyboard

**Files:**
- Create: `src/tex_config/keyboards/kodachi.py`
- Modify: `src/tex_config/keyboards/__init__.py`
- Modify: `src/tex_config/models.py`
- Modify: `tests/test_keyboards.py`

The Kodachi shares the same electrical matrix as the corrected Yoda2 but has FN1 at position 6,0 (fn_key) instead of 4,0 (right_alt).

- [ ] **Step 1: Add Kodachi tests**

Add the following class to `tests/test_keyboards.py`:

```python
class TestKodachiModel:
    @pytest.fixture()
    def kodachi(self) -> KeyboardModel:
        return KEYBOARDS["kodachi"]

    def test_kodachi_registered(self) -> None:
        assert "kodachi" in KEYBOARDS

    def test_kodachi_supported_layouts(self, kodachi: KeyboardModel) -> None:
        assert kodachi.supported_layouts == ["ansi"]

    # Same matrix as Yoda2
    def test_matrix_matches_yoda2_keys(self, kodachi: KeyboardModel) -> None:
        yoda2 = KEYBOARDS["yoda2"]
        assert set(kodachi.matrix.keys()) == set(yoda2.matrix.keys())

    def test_matrix_matches_yoda2_positions(self, kodachi: KeyboardModel) -> None:
        yoda2 = KEYBOARDS["yoda2"]
        for key, pos in kodachi.matrix.items():
            assert pos == yoda2.matrix[key], f"{key}: {pos:#x} != {yoda2.matrix[key]:#x}"

    def test_matrix_fn_key(self, kodachi: KeyboardModel) -> None:
        assert kodachi.matrix["fn_key"] == 0x30

    # FN1 positions differ from Yoda2
    def test_fn1_positions(self, kodachi: KeyboardModel) -> None:
        defaults = kodachi.get_defaults("ansi")
        assert defaults.fn_positions["fn1"] == [0x30, 0x46]

    def test_fn1_positions_differ_from_yoda2(self, kodachi: KeyboardModel) -> None:
        yoda2_defaults = KEYBOARDS["yoda2"].get_defaults("ansi")
        kodachi_defaults = kodachi.get_defaults("ansi")
        assert kodachi_defaults.fn_positions["fn1"] != yoda2_defaults.fn_positions["fn1"]

    # FN1 defaults same as Yoda2
    def test_fn1_default_left_arrow(self, kodachi: KeyboardModel) -> None:
        defaults = kodachi.get_defaults("ansi")
        assert defaults.fn1_defaults["left_arrow"] == "prev_track"

    def test_fn1_default_escape(self, kodachi: KeyboardModel) -> None:
        defaults = kodachi.get_defaults("ansi")
        assert defaults.fn1_defaults["escape"] == "shinobi_esc_fn"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_keyboards.py::TestKodachiModel -v`
Expected: FAIL — "kodachi" not in KEYBOARDS

- [ ] **Step 3: Create kodachi.py**

Create `src/tex_config/keyboards/kodachi.py`:

```python
"""TEX Kodachi keyboard model definition.

The Kodachi shares the same electrical matrix as the Yoda2 but has the FN1
activation key at position 6,0 (dedicated fn_key / G12) instead of the Yoda2's
4,0 (right_alt).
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
```

- [ ] **Step 4: Register Kodachi in __init__.py**

Add to the imports at the bottom of `src/tex_config/keyboards/__init__.py`:

```python
from tex_config.keyboards import kodachi as _kodachi  # noqa: E402, F401
```

- [ ] **Step 5: Add "kodachi" to the keyboard name type**

In `src/tex_config/models.py`, change line 40 from:

```python
KeyboardName = Literal["shinobi", "yoda2", "shura"]
```

to:

```python
KeyboardName = Literal["kodachi", "shinobi", "yoda2", "shura"]
```

- [ ] **Step 6: Run tests to verify they pass**

Run: `uv run pytest tests/test_keyboards.py::TestKodachiModel -v`
Expected: All PASS

- [ ] **Step 7: Run full test suite**

Run: `uv run pytest -v --tb=short`
Expected: All PASS

- [ ] **Step 8: Commit**

```bash
git add src/tex_config/keyboards/kodachi.py src/tex_config/keyboards/__init__.py src/tex_config/models.py tests/test_keyboards.py
git commit -m "feat: add Kodachi keyboard (same matrix as Yoda2, FN at fn_key position)"
```

---

### Task 4: Update registry test and run full validation

**Files:**
- Modify: `tests/test_keyboards.py`

- [ ] **Step 1: Update registry test for 4 keyboards**

In the `TestKeyboardRegistry` class, add:

```python
    def test_kodachi_registered(self) -> None:
        assert "kodachi" in KEYBOARDS

    def test_four_keyboards_registered(self) -> None:
        assert len(KEYBOARDS) == 4
```

- [ ] **Step 2: Run full test suite**

Run: `uv run pytest -v --tb=short`
Expected: All PASS

- [ ] **Step 3: Run type checker**

Run: `uv run mypy src/`
Expected: No errors

- [ ] **Step 4: Run linter**

Run: `uv run ruff check src/ tests/`
Expected: No errors

- [ ] **Step 5: Commit**

```bash
git add tests/test_keyboards.py
git commit -m "test: verify 4-keyboard registry and pass full validation"
```
