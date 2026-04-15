# ISO/JIS Layout Support Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add ISO and JIS layout support for all 4 keyboards by extending matrices with international key positions, adding layout-specific defaults, and making the resolver layout-aware.

**Architecture:** Matrices become supersets of all layouts (ANSI + ISO + JIS positions). Each layout gets its own `LayoutDefaults` with `key_assignments` declaring non-identity default keycodes. The resolver consults `key_assignments` when computing source keycodes for remap records. FN positions and FN1 defaults are layout-independent (reused across all three layouts).

**Tech Stack:** Python 3.14, pytest, pydantic

---

### Task 1: Add international keycodes

**Files:**
- Modify: `src/tex_config/keycode.py`
- Modify: `tests/test_keycode.py`

- [ ] **Step 1: Add keycode tests**

Add these entries to the `@pytest.mark.parametrize` list in `TestNameToCode` in `tests/test_keycode.py`, after the existing `("num_dot", 99)` entry:

```python
            ("non_us_hash", 50),
            ("non_us_backslash", 100),
            ("international1", 135),
            ("international2", 136),
            ("international3", 137),
            ("international4", 138),
            ("international5", 139),
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_keycode.py::TestNameToCode -v`
Expected: 7 FAIL — KeyError for each new name

- [ ] **Step 3: Add keycodes to the registry**

In `src/tex_config/keycode.py`, add after the `"num_dot": 99,` line:

```python
    # International keys (ISO/JIS)
    "non_us_hash": 50,  # CODE42 — ISO # key
    "non_us_backslash": 100,  # CODE45 — ISO <> key next to left shift
```

And add after the `"f24": 115,` line (before the `# Mouse keys` section):

```python
    # International keys (JIS)
    "international1": 135,  # CODE56 — JIS Ro (backslash/underscore)
    "international2": 136,  # CODE133 — JIS Katakana/Hiragana
    "international3": 137,  # CODE14 — JIS Yen/Pipe
    "international4": 138,  # CODE132 — JIS Henkan
    "international5": 139,  # CODE131 — JIS Muhenkan
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_keycode.py -v --tb=short`
Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/tex_config/keycode.py tests/test_keycode.py
git commit -m "feat: add international keycodes for ISO/JIS layout support"
```

---

### Task 2: Add ISO/JIS matrix positions to Shinobi

**Files:**
- Modify: `src/tex_config/keyboards/shinobi.py`
- Modify: `tests/test_keyboards.py`

- [ ] **Step 1: Add matrix position tests**

Add these tests to the `TestShinobiModel` class in `tests/test_keyboards.py`:

```python
    # ISO/JIS matrix positions
    def test_matrix_non_us_backslash(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["non_us_backslash"] == 0x1A  # colRow "3,2" — ISO key

    def test_matrix_international1(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["international1"] == 0x39  # colRow "7,1" — JIS Ro

    def test_matrix_international3(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["international3"] == 0x2E  # colRow "5,6" — JIS Yen

    def test_matrix_international5(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["international5"] == 0x6F  # colRow "13,7" — JIS Muhenkan

    def test_matrix_international2(self, shinobi: KeyboardModel) -> None:
        assert shinobi.matrix["international2"] == 0x6E  # colRow "13,6" — JIS Katakana
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_keyboards.py::TestShinobiModel -v`
Expected: 5 FAIL — KeyError for missing matrix keys

- [ ] **Step 3: Add matrix positions to shinobi.py**

In `src/tex_config/keyboards/shinobi.py`, add these entries to `SHINOBI_MATRIX`.

After the `"left_shift": 0x12,  # colRow "2,2"` line:

```python
    "non_us_backslash": 0x1A,  # colRow "3,2" — ISO key next to left shift
```

After the `"right_shift": 0x31,  # colRow "6,1"` line:

```python
    "international1": 0x39,  # colRow "7,1" — JIS Ro key
```

After the `"equal": 0x26,  # colRow "4,6"` line:

```python
    "international3": 0x2E,  # colRow "5,6" — JIS Yen key
```

After the `"vol_up": 0x67,  # colRow "12,7"` line (new section at end):

```python
    # Column 13 — JIS-only bottom row keys
    "international2": 0x6E,  # colRow "13,6" — JIS Katakana/Hiragana
    "international5": 0x6F,  # colRow "13,7" — JIS Muhenkan
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_keyboards.py::TestShinobiModel -v`
Expected: All PASS

- [ ] **Step 5: Run full test suite**

Run: `uv run pytest -v --tb=short`
Expected: All PASS

- [ ] **Step 6: Commit**

```bash
git add src/tex_config/keyboards/shinobi.py tests/test_keyboards.py
git commit -m "feat: add ISO/JIS matrix positions to Shinobi"
```

---

### Task 3: Add ISO/JIS matrix positions to Yoda2 and Kodachi

**Files:**
- Modify: `src/tex_config/keyboards/yoda2.py`
- Modify: `tests/test_keyboards.py`

The Yoda2 already has `split_backspace` at 0x2E. Rename it to `international3` (JIS yen position). Add 4 new positions. Kodachi inherits the matrix automatically.

- [ ] **Step 1: Update tests**

In `tests/test_keyboards.py`, in the `TestYoda2Model` class:

Replace `test_matrix_split_backspace`:
```python
    def test_matrix_international3(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["international3"] == 0x2E  # colRow "5,6" — JIS Yen / split backspace
```

Update `test_matrix_key_count`:
```python
    def test_matrix_key_count(self, yoda2: KeyboardModel) -> None:
        # 95 ANSI + 4 ISO/JIS positions = 99 (split_backspace renamed to international3)
        assert len(yoda2.matrix) == 99
```

Add new ISO/JIS tests:
```python
    # ISO/JIS matrix positions
    def test_matrix_non_us_backslash(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["non_us_backslash"] == 0x1A  # colRow "3,2"

    def test_matrix_international1(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["international1"] == 0x39  # colRow "7,1"

    def test_matrix_international5(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["international5"] == 0x6F  # colRow "13,7"

    def test_matrix_international2(self, yoda2: KeyboardModel) -> None:
        assert yoda2.matrix["international2"] == 0x6E  # colRow "13,6"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_keyboards.py::TestYoda2Model -v`
Expected: Multiple FAIL

- [ ] **Step 3: Update yoda2.py**

In `src/tex_config/keyboards/yoda2.py`:

Rename `split_backspace` to `international3`:
```python
    "international3": 0x2E,  # colRow "5,6" — JIS Yen key / DIY split backspace
```

Add after `"left_shift": 0x12,  # colRow "2,2"`:
```python
    "non_us_backslash": 0x1A,  # colRow "3,2" — ISO key next to left shift
```

Add after `"right_shift": 0x31,  # colRow "6,1"`:
```python
    "international1": 0x39,  # colRow "7,1" — JIS Ro key
```

Add at the end of the matrix (new section):
```python
    # Column 13 — JIS-only bottom row keys
    "international2": 0x6E,  # colRow "13,6" — JIS Katakana/Hiragana
    "international5": 0x6F,  # colRow "13,7" — JIS Muhenkan
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_keyboards.py::TestYoda2Model tests/test_keyboards.py::TestKodachiModel -v`
Expected: All PASS (Kodachi inherits the updated matrix)

- [ ] **Step 5: Run full test suite**

Run: `uv run pytest -v --tb=short`
Expected: All PASS

- [ ] **Step 6: Commit**

```bash
git add src/tex_config/keyboards/yoda2.py tests/test_keyboards.py
git commit -m "feat: add ISO/JIS matrix positions to Yoda2 (Kodachi inherits)"
```

---

### Task 4: Add ISO/JIS matrix positions to Shura

**Files:**
- Modify: `src/tex_config/keyboards/shura.py`
- Modify: `tests/test_keyboards.py`

The Shura puts muhenkan/katakana at different positions (bottom-row gaps 3,0 and 5,0) than the Shinobi/Yoda2 (column 13).

- [ ] **Step 1: Add matrix tests**

Add to `TestShuraModel` in `tests/test_keyboards.py`:

```python
    # ISO/JIS matrix positions
    def test_matrix_non_us_backslash(self, shura: KeyboardModel) -> None:
        assert shura.matrix["non_us_backslash"] == 0x1A  # colRow "3,2"

    def test_matrix_international1(self, shura: KeyboardModel) -> None:
        assert shura.matrix["international1"] == 0x39  # colRow "7,1"

    def test_matrix_international3(self, shura: KeyboardModel) -> None:
        assert shura.matrix["international3"] == 0x2E  # colRow "5,6" — JIS Yen

    def test_matrix_international5(self, shura: KeyboardModel) -> None:
        assert shura.matrix["international5"] == 0x18  # colRow "3,0" — JIS Muhenkan (bottom row gap)

    def test_matrix_international2(self, shura: KeyboardModel) -> None:
        assert shura.matrix["international2"] == 0x28  # colRow "5,0" — JIS Katakana (bottom row gap)
```

Update the key count test:
```python
    def test_matrix_key_count(self, shura: KeyboardModel) -> None:
        # 69 ANSI + 5 ISO/JIS = 74
        assert len(shura.matrix) == 74
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_keyboards.py::TestShuraModel -v`
Expected: 5 FAIL + 1 FAIL (count)

- [ ] **Step 3: Add matrix positions to shura.py**

In `src/tex_config/keyboards/shura.py`:

Add after `"left_alt": 0x10,  # colRow "2,0"`:
```python
    "international5": 0x18,  # colRow "3,0" — JIS Muhenkan (ANSI: unused gap)
```

Add after `"spacebar": 0x20,  # colRow "4,0"`:
```python
    "international2": 0x28,  # colRow "5,0" — JIS Katakana (ANSI: unused gap)
```

Add after `"left_shift": 0x12,  # colRow "2,2"`:
```python
    "non_us_backslash": 0x1A,  # colRow "3,2" — ISO key next to left shift
```

Add after `"equal": 0x26,  # colRow "4,6"`:
```python
    "international3": 0x2E,  # colRow "5,6" — JIS Yen key
```

Add after `"right_shift": 0x31,  # colRow "6,1"`:
```python
    "international1": 0x39,  # colRow "7,1" — JIS Ro key
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_keyboards.py::TestShuraModel -v`
Expected: All PASS

- [ ] **Step 5: Run full test suite**

Run: `uv run pytest -v --tb=short`
Expected: All PASS

- [ ] **Step 6: Commit**

```bash
git add src/tex_config/keyboards/shura.py tests/test_keyboards.py
git commit -m "feat: add ISO/JIS matrix positions to Shura"
```

---

### Task 5: Add ISO/JIS LayoutDefaults to Shinobi

**Files:**
- Modify: `src/tex_config/keyboards/shinobi.py`
- Modify: `tests/test_keyboards.py`

- [ ] **Step 1: Add layout default tests**

Add to `TestShinobiModel` in `tests/test_keyboards.py`:

```python
    # ISO defaults
    def test_iso_fn_key_sends_right_alt(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("iso")
        assert defaults.key_assignments[("fn_key", "normal")] == "right_alt"

    def test_iso_backslash_sends_enter(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("iso")
        assert defaults.key_assignments[("backslash", "normal")] == "enter"

    def test_iso_enter_sends_backslash(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("iso")
        assert defaults.key_assignments[("enter", "normal")] == "backslash"

    def test_iso_fn_positions_same_as_ansi(self, shinobi: KeyboardModel) -> None:
        ansi = shinobi.get_defaults("ansi")
        iso = shinobi.get_defaults("iso")
        assert iso.fn_positions == ansi.fn_positions

    def test_iso_fn1_defaults_same_as_ansi(self, shinobi: KeyboardModel) -> None:
        ansi = shinobi.get_defaults("ansi")
        iso = shinobi.get_defaults("iso")
        assert iso.fn1_defaults == ansi.fn1_defaults

    # JIS defaults
    def test_jis_fn_key_sends_right_alt(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("jis")
        assert defaults.key_assignments[("fn_key", "normal")] == "right_alt"

    def test_jis_backslash_sends_enter(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("jis")
        assert defaults.key_assignments[("backslash", "normal")] == "enter"

    def test_jis_enter_sends_backslash(self, shinobi: KeyboardModel) -> None:
        defaults = shinobi.get_defaults("jis")
        assert defaults.key_assignments[("enter", "normal")] == "backslash"

    def test_jis_fn_positions_same_as_ansi(self, shinobi: KeyboardModel) -> None:
        ansi = shinobi.get_defaults("ansi")
        jis = shinobi.get_defaults("jis")
        assert jis.fn_positions == ansi.fn_positions
```

Also update the existing `test_supported_layouts` to expect all three:
```python
    def test_supported_layouts(self, shinobi: KeyboardModel) -> None:
        assert shinobi.supported_layouts == ["ansi", "iso", "jis"]
```

(Remove the duplicate `test_supported_layouts_all` — just update the existing one.)

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_keyboards.py::TestShinobiModel -v`
Expected: Multiple FAIL — iso/jis not in supported_layouts, get_defaults("iso") raises KeyError

- [ ] **Step 3: Add ISO/JIS defaults to shinobi.py**

In `src/tex_config/keyboards/shinobi.py`, add after the `_ANSI_DEFAULTS` definition:

```python
_ISO_KEY_ASSIGNMENTS: dict[tuple[str, str], str] = {
    ("fn_key", "normal"): "right_alt",
    ("backslash", "normal"): "enter",
    ("enter", "normal"): "backslash",
}

_ISO_DEFAULTS = LayoutDefaults(
    key_assignments=_ISO_KEY_ASSIGNMENTS,
    fn_positions={"fn1": [0x30, 0x46]},
    fn1_defaults=_SHINOBI_FN1_DEFAULTS,
)

_JIS_KEY_ASSIGNMENTS: dict[tuple[str, str], str] = {
    ("fn_key", "normal"): "right_alt",
    ("backslash", "normal"): "enter",
    ("enter", "normal"): "backslash",
}

_JIS_DEFAULTS = LayoutDefaults(
    key_assignments=_JIS_KEY_ASSIGNMENTS,
    fn_positions={"fn1": [0x30, 0x46]},
    fn1_defaults=_SHINOBI_FN1_DEFAULTS,
)
```

Update the `SHINOBI` model:
```python
SHINOBI = KeyboardModel(
    name="shinobi",
    supported_layouts=["ansi", "iso", "jis"],
    matrix=SHINOBI_MATRIX,
    available_keys=list(SHINOBI_MATRIX.keys()),
    _defaults={"ansi": _ANSI_DEFAULTS, "iso": _ISO_DEFAULTS, "jis": _JIS_DEFAULTS},
)
```

Remove the old `# ISO and JIS have different bottom-row defaults...` comment.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_keyboards.py::TestShinobiModel -v`
Expected: All PASS

- [ ] **Step 5: Run full test suite**

Run: `uv run pytest -v --tb=short`
Expected: All PASS

- [ ] **Step 6: Commit**

```bash
git add src/tex_config/keyboards/shinobi.py tests/test_keyboards.py
git commit -m "feat: add ISO/JIS layout defaults to Shinobi"
```

---

### Task 6: Add ISO/JIS LayoutDefaults to Yoda2, Kodachi, and Shura

**Files:**
- Modify: `src/tex_config/keyboards/yoda2.py`
- Modify: `src/tex_config/keyboards/kodachi.py`
- Modify: `src/tex_config/keyboards/shura.py`
- Modify: `tests/test_keyboards.py`

- [ ] **Step 1: Add layout tests for all three keyboards**

Add to `TestYoda2Model`:
```python
    def test_yoda2_supports_all_layouts(self, yoda2: KeyboardModel) -> None:
        assert yoda2.supported_layouts == ["ansi", "iso", "jis"]

    def test_iso_fn_key_sends_right_alt(self, yoda2: KeyboardModel) -> None:
        defaults = yoda2.get_defaults("iso")
        assert defaults.key_assignments[("fn_key", "normal")] == "right_alt"

    def test_iso_fn_positions_same_as_ansi(self, yoda2: KeyboardModel) -> None:
        ansi = yoda2.get_defaults("ansi")
        iso = yoda2.get_defaults("iso")
        assert iso.fn_positions == ansi.fn_positions
```

Update existing `test_yoda2_supported_layouts`:
```python
    def test_yoda2_supported_layouts(self, yoda2: KeyboardModel) -> None:
        assert yoda2.supported_layouts == ["ansi", "iso", "jis"]
```

Add to `TestKodachiModel`:
```python
    def test_kodachi_supports_all_layouts(self, kodachi: KeyboardModel) -> None:
        assert kodachi.supported_layouts == ["ansi", "iso", "jis"]

    def test_iso_fn1_positions(self, kodachi: KeyboardModel) -> None:
        defaults = kodachi.get_defaults("iso")
        assert defaults.fn_positions["fn1"] == [0x30, 0x46]
```

Update existing `test_kodachi_supported_layouts`:
```python
    def test_kodachi_supported_layouts(self, kodachi: KeyboardModel) -> None:
        assert kodachi.supported_layouts == ["ansi", "iso", "jis"]
```

Add to `TestShuraModel`:
```python
    def test_shura_supports_all_layouts(self, shura: KeyboardModel) -> None:
        assert shura.supported_layouts == ["ansi", "iso", "jis"]

    def test_iso_backslash_sends_enter(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("iso")
        assert defaults.key_assignments[("backslash", "normal")] == "enter"

    def test_jis_escape_sends_grave(self, shura: KeyboardModel) -> None:
        defaults = shura.get_defaults("jis")
        assert defaults.key_assignments[("escape", "normal")] == "grave"

    def test_iso_fn_positions_same_as_ansi(self, shura: KeyboardModel) -> None:
        ansi = shura.get_defaults("ansi")
        iso = shura.get_defaults("iso")
        assert iso.fn_positions == ansi.fn_positions
```

Update existing `test_shura_supported_layouts`:
```python
    def test_shura_supported_layouts(self, shura: KeyboardModel) -> None:
        assert shura.supported_layouts == ["ansi", "iso", "jis"]
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_keyboards.py -v -k "supports_all_layouts or iso_ or jis_"`
Expected: Multiple FAIL

- [ ] **Step 3: Add ISO/JIS defaults to yoda2.py**

In `src/tex_config/keyboards/yoda2.py`, add after `_ANSI_DEFAULTS`:

```python
_ISO_KEY_ASSIGNMENTS: dict[tuple[str, str], str] = {
    ("fn_key", "normal"): "right_alt",
    ("backslash", "normal"): "enter",
    ("enter", "normal"): "backslash",
}

_ISO_DEFAULTS = LayoutDefaults(
    key_assignments=_ISO_KEY_ASSIGNMENTS,
    fn_positions={"fn1": [0x20, 0x46]},
    fn1_defaults=_YODA2_FN1_DEFAULTS,
)

_JIS_KEY_ASSIGNMENTS: dict[tuple[str, str], str] = {
    ("fn_key", "normal"): "right_alt",
    ("backslash", "normal"): "enter",
    ("enter", "normal"): "backslash",
}

_JIS_DEFAULTS = LayoutDefaults(
    key_assignments=_JIS_KEY_ASSIGNMENTS,
    fn_positions={"fn1": [0x20, 0x46]},
    fn1_defaults=_YODA2_FN1_DEFAULTS,
)
```

Update the YODA2 model:
```python
YODA2 = KeyboardModel(
    name="yoda2",
    supported_layouts=["ansi", "iso", "jis"],
    matrix=YODA2_MATRIX,
    available_keys=list(YODA2_MATRIX.keys()),
    _defaults={"ansi": _ANSI_DEFAULTS, "iso": _ISO_DEFAULTS, "jis": _JIS_DEFAULTS},
)
```

- [ ] **Step 4: Add ISO/JIS defaults to kodachi.py**

In `src/tex_config/keyboards/kodachi.py`, add after `_ANSI_DEFAULTS`:

```python
_ISO_KEY_ASSIGNMENTS: dict[tuple[str, str], str] = {
    ("fn_key", "normal"): "right_alt",
    ("backslash", "normal"): "enter",
    ("enter", "normal"): "backslash",
}

_ISO_DEFAULTS = LayoutDefaults(
    key_assignments=_ISO_KEY_ASSIGNMENTS,
    fn_positions={"fn1": [0x30, 0x46]},
    fn1_defaults=_KODACHI_FN1_DEFAULTS,
)

_JIS_KEY_ASSIGNMENTS: dict[tuple[str, str], str] = {
    ("fn_key", "normal"): "right_alt",
    ("backslash", "normal"): "enter",
    ("enter", "normal"): "backslash",
}

_JIS_DEFAULTS = LayoutDefaults(
    key_assignments=_JIS_KEY_ASSIGNMENTS,
    fn_positions={"fn1": [0x30, 0x46]},
    fn1_defaults=_KODACHI_FN1_DEFAULTS,
)
```

Update the KODACHI model:
```python
KODACHI = KeyboardModel(
    name="kodachi",
    supported_layouts=["ansi", "iso", "jis"],
    matrix=YODA2_MATRIX,
    available_keys=list(YODA2_MATRIX.keys()),
    _defaults={"ansi": _ANSI_DEFAULTS, "iso": _ISO_DEFAULTS, "jis": _JIS_DEFAULTS},
)
```

- [ ] **Step 5: Add ISO/JIS defaults to shura.py**

In `src/tex_config/keyboards/shura.py`, add after `_ANSI_DEFAULTS`:

```python
_SHURA_ISO_KEY_ASSIGNMENTS: dict[tuple[str, str], str] = {
    ("backslash", "normal"): "enter",
    ("enter", "normal"): "backslash",
}

_ISO_DEFAULTS = LayoutDefaults(
    key_assignments=_SHURA_ISO_KEY_ASSIGNMENTS,
    fn_positions={"fn1": [0x2C, 0x46]},
    fn1_defaults=_SHURA_FN1_DEFAULTS,
)

_SHURA_JIS_KEY_ASSIGNMENTS: dict[tuple[str, str], str] = {
    ("escape", "normal"): "grave",
    ("backslash", "normal"): "enter",
    ("enter", "normal"): "backslash",
}

_JIS_DEFAULTS = LayoutDefaults(
    key_assignments=_SHURA_JIS_KEY_ASSIGNMENTS,
    fn_positions={"fn1": [0x2C, 0x46]},
    fn1_defaults=_SHURA_FN1_DEFAULTS,
)
```

Update the SHURA model:
```python
SHURA = KeyboardModel(
    name="shura",
    supported_layouts=["ansi", "iso", "jis"],
    matrix=SHURA_MATRIX,
    available_keys=list(SHURA_MATRIX.keys()),
    _defaults={"ansi": _ANSI_DEFAULTS, "iso": _ISO_DEFAULTS, "jis": _JIS_DEFAULTS},
)
```

- [ ] **Step 6: Run tests to verify they pass**

Run: `uv run pytest tests/test_keyboards.py -v --tb=short`
Expected: All PASS

- [ ] **Step 7: Run full test suite**

Run: `uv run pytest -v --tb=short`
Expected: All PASS

- [ ] **Step 8: Commit**

```bash
git add src/tex_config/keyboards/yoda2.py src/tex_config/keyboards/kodachi.py src/tex_config/keyboards/shura.py tests/test_keyboards.py
git commit -m "feat: add ISO/JIS layout defaults to Yoda2, Kodachi, and Shura"
```

---

### Task 7: Make resolver layout-aware via key_assignments

**Files:**
- Modify: `src/tex_config/resolver.py`
- Modify: `tests/test_resolver.py`

The resolver must consult `key_assignments` when computing the source keycode for remap records. This is the core behavioral change for ISO/JIS support.

- [ ] **Step 1: Add resolver tests for layout-aware source keycode**

Add to `tests/test_resolver.py`:

```python
class TestIsoJisSourceKeycode:
    """ISO/JIS layouts use key_assignments to determine source keycodes."""

    def test_ansi_fn_key_remap_uses_fn_key_code(self) -> None:
        """In ANSI, remapping fn_key uses G12 (203) as source."""
        cfg = Config(
            keyboard="shinobi",
            layout="ansi",
            profiles={
                "profile_1": ProfileConfig(
                    layers={"normal": {"fn_key": "left_control"}}
                )
            },
        )
        result = resolve(cfg)
        # fn_key=203 (G12), left_control=224
        assert result.profiles[0].key_changes[(203, 0)] == 224

    def test_iso_fn_key_remap_uses_right_alt_code(self) -> None:
        """In ISO, fn_key position defaults to right_alt, so source is R_ALT (230)."""
        cfg = Config(
            keyboard="shinobi",
            layout="iso",
            profiles={
                "profile_1": ProfileConfig(
                    layers={"normal": {"fn_key": "left_control"}}
                )
            },
        )
        result = resolve(cfg)
        # ISO fn_key default is right_alt=230, left_control=224
        assert result.profiles[0].key_changes[(230, 0)] == 224

    def test_iso_backslash_remap_uses_enter_code(self) -> None:
        """In ISO, backslash position defaults to enter, so source is ENTER (40)."""
        cfg = Config(
            keyboard="shinobi",
            layout="iso",
            profiles={
                "profile_1": ProfileConfig(
                    layers={"normal": {"backslash": "grave"}}
                )
            },
        )
        result = resolve(cfg)
        # ISO backslash default is enter=40, grave=53
        assert result.profiles[0].key_changes[(40, 0)] == 53

    def test_jis_shura_escape_remap_uses_grave_code(self) -> None:
        """In Shura JIS, escape position defaults to grave, so source is GRAVE (53)."""
        cfg = Config(
            keyboard="shura",
            layout="jis",
            profiles={
                "profile_1": ProfileConfig(
                    layers={"normal": {"escape": "capslock"}}
                )
            },
        )
        result = resolve(cfg)
        # Shura JIS escape default is grave=53, capslock=57
        assert result.profiles[0].key_changes[(53, 0)] == 57

    def test_ansi_unchanged_no_key_assignments(self) -> None:
        """ANSI capslock remap still uses identity keycode (no key_assignments)."""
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
        assert result.profiles[0].key_changes[(57, 0)] == 224
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_resolver.py::TestIsoJisSourceKeycode -v`
Expected: `test_iso_fn_key_remap_uses_right_alt_code` and `test_iso_backslash_remap_uses_enter_code` and `test_jis_shura_escape_remap_uses_grave_code` FAIL (wrong source keycode — still using identity). The ANSI tests should PASS.

- [ ] **Step 3: Update the resolver**

In `src/tex_config/resolver.py`, change the key remap loop inside `resolve()`.

Replace this block (around line 134-146):
```python
                for source_name, target_name in remaps.items():
                    src = name_to_code(source_name)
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
```

With:
```python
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
```

The only change is the two new lines that look up `default_name` from `key_assignments` before calling `name_to_code`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_resolver.py -v --tb=short`
Expected: All PASS

- [ ] **Step 5: Run full test suite**

Run: `uv run pytest -v --tb=short`
Expected: All PASS

- [ ] **Step 6: Run type checker and linter**

Run: `uv run mypy src/ && uv run ruff check src/ tests/`
Expected: No errors

- [ ] **Step 7: Commit**

```bash
git add src/tex_config/resolver.py tests/test_resolver.py
git commit -m "feat: make resolver layout-aware via key_assignments for ISO/JIS"
```
