# TEX Config Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python CLI tool (`tex-config`) that reads declarative YAML configs and produces `.TEX` binary firmware files for TEX keyboards.

**Architecture:** Pipeline design — YAML → Pydantic validation → resolve overrides against keyboard defaults → binary encode → `.TEX` file. Each stage is a separate module with clear interfaces. Delta-only encoding: only changed keys are written to the binary.

**Tech Stack:** Python 3.12+, Pydantic v2, Click, PyYAML, pytest, ruff, mypy, uv, pre-commit

**Spec:** `docs/specs/2026-04-15-tex-config-design.md`

**Reference data already captured in this repo:**
- `tex.pretty.js` — beautified web configurator JS containing `TEX.KEYCODE` and `TEX.LAYOUT`
- `tex_yoda_2_configurator/` — cloned open-source repo with verified key declarations
- `default.tex`, `caps2ctrl.tex`, `multi.tex`, `fn1test.tex`, `fntest2.tex`, `macro.tex`, `macro2.tex`, `combo.tex` — binary fixtures captured from web configurator with known JSON payloads

---

## File Map

| File | Responsibility |
|------|---------------|
| `pyproject.toml` | Project metadata, dependencies, CLI entry point, ruff/mypy config |
| `.pre-commit-config.yaml` | Pre-commit hooks for ruff and mypy |
| `src/tex_config/__init__.py` | Package version |
| `src/tex_config/keycode.py` | USB HID keycode ↔ human name registry, char-to-key mapping for macro text |
| `src/tex_config/keyboards/__init__.py` | `KeyboardModel` dataclass + `KEYBOARDS` registry dict |
| `src/tex_config/keyboards/shinobi.py` | Shinobi model: matrix positions, defaults, available keys |
| `src/tex_config/keyboards/yoda2.py` | Yoda2 model: matrix positions, defaults, available keys |
| `src/tex_config/keyboards/shura.py` | Shura model: matrix positions, defaults, available keys |
| `src/tex_config/models.py` | Pydantic `Config`, `ProfileConfig`, `MacroConfig`, `MacroStep` |
| `src/tex_config/resolver.py` | Merge config overrides with keyboard defaults → `ResolvedConfig` |
| `src/tex_config/binary.py` | CYFI binary encoder |
| `src/tex_config/cli.py` | Click CLI: `build` and `schema` commands |
| `tests/conftest.py` | Shared fixtures |
| `tests/test_keycode.py` | Keycode registry tests |
| `tests/test_models.py` | Config validation tests |
| `tests/test_resolver.py` | Resolver logic tests |
| `tests/test_binary.py` | Binary encoding tests against web configurator fixtures |
| `tests/test_cli.py` | CLI integration tests |
| `tests/fixtures/` | Known-good `.TEX` files from web configurator |
| `examples/shinobi-example.yaml` | Example config file |

---

## Task 1: Project Scaffolding

**Files:**
- Create: `pyproject.toml`
- Create: `.pre-commit-config.yaml`
- Create: `src/tex_config/__init__.py`

- [ ] **Step 1: Create `pyproject.toml`**

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "tex-config"
version = "0.1.0"
description = "Declarative configuration tool for TEX keyboards"
readme = "README.md"
requires-python = ">=3.12"
license = "MIT"
dependencies = [
    "click>=8.1",
    "pydantic>=2.0",
    "pyyaml>=6.0",
]

[project.scripts]
tex-config = "tex_config.cli:main"

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --tb=short"

[tool.ruff]
target-version = "py312"
src = ["src"]

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM", "RUF"]

[tool.mypy]
python_version = "3.12"
strict = true
warn_return_any = true
warn_unused_configs = true
plugins = ["pydantic.mypy"]

[tool.hatch.build.targets.wheel]
packages = ["src/tex_config"]
```

- [ ] **Step 2: Create `.pre-commit-config.yaml`**

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.6
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.14.1
    hooks:
      - id: mypy
        additional_dependencies: [pydantic>=2.0]
        args: [--strict]
```

- [ ] **Step 3: Create `src/tex_config/__init__.py`**

```python
"""TEX keyboard configuration tool."""

__version__ = "0.1.0"
```

- [ ] **Step 4: Initialize project with uv and install dependencies**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv venv
uv pip install -e ".[dev]" 2>/dev/null || uv pip install -e .
uv pip install pytest ruff mypy pre-commit pydantic click pyyaml
```

Expected: Dependencies install successfully, virtual environment created.

- [ ] **Step 5: Verify tooling works**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv run ruff check src/ --quiet
uv run python -c "import tex_config; print(tex_config.__version__)"
```

Expected: No lint errors. Prints `0.1.0`.

- [ ] **Step 6: Initialize git repo and commit**

Run:
```bash
cd /home/james.ferguson/src/shinobi
git init
echo -e "__pycache__/\n*.pyc\n.venv/\n*.egg-info/\ndist/\n.mypy_cache/\n.ruff_cache/" > .gitignore
git add pyproject.toml .pre-commit-config.yaml .gitignore src/tex_config/__init__.py
git commit -m "chore: scaffold tex-config project with pyproject.toml and tooling"
```

---

## Task 2: Keycode Registry

**Files:**
- Create: `src/tex_config/keycode.py`
- Create: `tests/test_keycode.py`

- [ ] **Step 1: Write failing tests for keycode registry**

Create `tests/test_keycode.py`:

```python
from tex_config.keycode import (
    KEYCODES,
    char_to_key,
    code_to_name,
    name_to_code,
)


def test_name_to_code_letter_a():
    assert name_to_code("a") == 0x04


def test_name_to_code_capslock():
    assert name_to_code("capslock") == 0x39


def test_name_to_code_left_control():
    assert name_to_code("left_control") == 0xE0


def test_name_to_code_f1():
    assert name_to_code("f1") == 0x3A


def test_name_to_code_unknown_raises():
    import pytest

    with pytest.raises(KeyError):
        name_to_code("nonexistent_key")


def test_code_to_name_round_trip():
    for name, code in KEYCODES.items():
        assert code_to_name(code) == name


def test_no_duplicate_names():
    names = list(KEYCODES.keys())
    assert len(names) == len(set(names))


def test_no_duplicate_codes():
    codes = list(KEYCODES.values())
    assert len(codes) == len(set(codes))


def test_char_to_key_lowercase():
    key, shifted = char_to_key("a")
    assert key == "a"
    assert shifted is False


def test_char_to_key_uppercase():
    key, shifted = char_to_key("A")
    assert key == "a"
    assert shifted is True


def test_char_to_key_digit():
    key, shifted = char_to_key("1")
    assert key == "1"
    assert shifted is False


def test_char_to_key_shifted_symbol():
    key, shifted = char_to_key("!")
    assert key == "1"
    assert shifted is True


def test_char_to_key_space():
    key, shifted = char_to_key(" ")
    assert key == "spacebar"
    assert shifted is False


def test_char_to_key_unsupported_raises():
    import pytest

    with pytest.raises(ValueError, match="Cannot map character"):
        char_to_key("é")


def test_media_keys_exist():
    assert name_to_code("play_pause") == 0xF0
    assert name_to_code("mute") == 0xF4
    assert name_to_code("vol_up") == 0xF6
    assert name_to_code("vol_down") == 0xF5


def test_fn_keys_exist():
    assert name_to_code("fn1") == 0xE8
    assert name_to_code("fn2") == 0xDE
    assert name_to_code("fn3") == 0xDC
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_keycode.py -v`

Expected: FAIL — `ModuleNotFoundError: No module named 'tex_config.keycode'`

- [ ] **Step 3: Implement keycode registry**

Create `src/tex_config/keycode.py`:

```python
"""USB HID keycode registry and character-to-key mapping.

Single source of truth for all key name ↔ numeric code translations.
Key names are lowercase, human-readable identifiers used in config files.
Codes are USB HID usage codes as used by TEX keyboard firmware.
"""

# Mapping of human-readable key name → USB HID keycode.
# Sourced from the TEX web configurator's TEX.KEYCODE object
# and cross-referenced with the USB HID Usage Tables specification.
KEYCODES: dict[str, int] = {
    # Letters
    "a": 0x04, "b": 0x05, "c": 0x06, "d": 0x07,
    "e": 0x08, "f": 0x09, "g": 0x0A, "h": 0x0B,
    "i": 0x0C, "j": 0x0D, "k": 0x0E, "l": 0x0F,
    "m": 0x10, "n": 0x11, "o": 0x12, "p": 0x13,
    "q": 0x14, "r": 0x15, "s": 0x16, "t": 0x17,
    "u": 0x18, "v": 0x19, "w": 0x1A, "x": 0x1B,
    "y": 0x1C, "z": 0x1D,
    # Digits
    "1": 0x1E, "2": 0x1F, "3": 0x20, "4": 0x21,
    "5": 0x22, "6": 0x23, "7": 0x24, "8": 0x25,
    "9": 0x26, "0": 0x27,
    # Control keys
    "enter": 0x28, "escape": 0x29, "backspace": 0x2A,
    "tab": 0x2B, "spacebar": 0x2C,
    # Symbols
    "minus": 0x2D, "equal": 0x2E,
    "left_bracket": 0x2F, "right_bracket": 0x30,
    "backslash": 0x31,
    "semicolon": 0x33, "apostrophe": 0x34,
    "grave": 0x35, "comma": 0x36, "period": 0x37,
    "slash": 0x38,
    # Lock keys
    "capslock": 0x39,
    # Function keys
    "f1": 0x3A, "f2": 0x3B, "f3": 0x3C, "f4": 0x3D,
    "f5": 0x3E, "f6": 0x3F, "f7": 0x40, "f8": 0x41,
    "f9": 0x42, "f10": 0x43, "f11": 0x44, "f12": 0x45,
    "f13": 0x68, "f14": 0x69, "f15": 0x6A, "f16": 0x6B,
    "f17": 0x6C, "f18": 0x6D, "f19": 0x6E, "f20": 0x6F,
    "f21": 0x70, "f22": 0x71, "f23": 0x72, "f24": 0x73,
    # Navigation
    "print_screen": 0x46, "scroll_lock": 0x47, "pause": 0x48,
    "insert": 0x49, "home": 0x4A, "page_up": 0x4B,
    "delete": 0x4C, "end": 0x4D, "page_down": 0x4E,
    "right_arrow": 0x4F, "left_arrow": 0x50,
    "down_arrow": 0x51, "up_arrow": 0x52,
    # Numpad
    "num_lock": 0x53, "num_divide": 0x54, "num_multiply": 0x55,
    "num_minus": 0x56, "num_plus": 0x57, "num_enter": 0x58,
    "num_1": 0x59, "num_2": 0x5A, "num_3": 0x5B,
    "num_4": 0x5C, "num_5": 0x5D, "num_6": 0x5E,
    "num_7": 0x5F, "num_8": 0x60, "num_9": 0x61,
    "num_0": 0x62, "num_dot": 0x63,
    # Misc
    "application": 0x65,
    # Modifiers
    "left_control": 0xE0, "left_shift": 0xE1,
    "left_alt": 0xE2, "left_win": 0xE3,
    "right_control": 0xE4, "right_shift": 0xE5,
    "right_alt": 0xE6, "right_win": 0xE7,
    # TEX FN keys (TEX-specific, not standard HID)
    "fn1": 0xE8, "fn2": 0xDE, "fn3": 0xDC,
    # Mouse buttons (TEX-specific)
    "mouse_left": 0xB0, "mouse_right": 0xB1,
    "mouse_middle": 0xB2,
    # TEX trackpoint/mouse extensions
    "mouse_btn1": 0xB0, "mouse_btn2": 0xB1,
    "mouse_btn3": 0xB2, "mouse_btn4": 0xB3,
    "mouse_btn5": 0xB4,
    # Media keys (TEX-specific encoding)
    "play_pause": 0xF0, "stop": 0xF1,
    "prev_track": 0xF2, "next_track": 0xF3,
    "mute": 0xF4, "vol_down": 0xF5, "vol_up": 0xF6,
    # Browser keys
    "web_search": 0xF7, "web_home": 0xF8,
    "web_back": 0xF9, "web_forward": 0xFA,
    "web_stop": 0xFB, "web_refresh": 0xFC,
    "web_favorites": 0xFD,
    # Application launch
    "media_select": 0xEC, "mail": 0xED,
    "calculator": 0xEE, "my_computer": 0xEF,
    # ACPI
    "acpi_power": 0xE9, "acpi_sleep": 0xEA, "acpi_wake": 0xEB,
    # TEX special
    "disable": 0xFF,
}

# Reverse mapping: code → name
_CODE_TO_NAME: dict[int, str] = {v: k for k, v in KEYCODES.items()}


def name_to_code(name: str) -> int:
    """Look up USB HID keycode by human-readable name. Raises KeyError if unknown."""
    return KEYCODES[name]


def code_to_name(code: int) -> str:
    """Look up human-readable name by USB HID keycode. Raises KeyError if unknown."""
    return _CODE_TO_NAME[code]


def is_valid_key_name(name: str) -> bool:
    """Check whether a key name exists in the registry."""
    return name in KEYCODES


# Character → (key_name, needs_shift) mapping for macro text expansion.
# Based on US ANSI keyboard layout.
_CHAR_TO_KEY: dict[str, tuple[str, bool]] = {}

# Lowercase letters
for _c in "abcdefghijklmnopqrstuvwxyz":
    _CHAR_TO_KEY[_c] = (_c, False)

# Uppercase letters
for _c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    _CHAR_TO_KEY[_c] = (_c.lower(), True)

# Digits (unshifted)
for _c in "1234567890":
    _CHAR_TO_KEY[_c] = (_c, False)

# Unshifted symbols
_UNSHIFTED_SYMBOLS: dict[str, str] = {
    "-": "minus", "=": "equal", "[": "left_bracket", "]": "right_bracket",
    "\\": "backslash", ";": "semicolon", "'": "apostrophe",
    "`": "grave", ",": "comma", ".": "period", "/": "slash",
}
for _char, _key in _UNSHIFTED_SYMBOLS.items():
    _CHAR_TO_KEY[_char] = (_key, False)

# Shifted symbols (US ANSI layout)
_SHIFTED_SYMBOLS: dict[str, str] = {
    "!": "1", "@": "2", "#": "3", "$": "4", "%": "5",
    "^": "6", "&": "7", "*": "8", "(": "9", ")": "0",
    "_": "minus", "+": "equal", "{": "left_bracket", "}": "right_bracket",
    "|": "backslash", ":": "semicolon", '"': "apostrophe",
    "~": "grave", "<": "comma", ">": "period", "?": "slash",
}
for _char, _key in _SHIFTED_SYMBOLS.items():
    _CHAR_TO_KEY[_char] = (_key, True)

# Whitespace
_CHAR_TO_KEY[" "] = ("spacebar", False)
_CHAR_TO_KEY["\n"] = ("enter", False)
_CHAR_TO_KEY["\t"] = ("tab", False)


def char_to_key(char: str) -> tuple[str, bool]:
    """Map a single character to (key_name, needs_shift).

    Used for macro text expansion. Based on US ANSI layout.
    Raises ValueError for unmappable characters.
    """
    result = _CHAR_TO_KEY.get(char)
    if result is None:
        raise ValueError(f"Cannot map character {char!r} (U+{ord(char):04X}) to a USB HID keycode")
    return result
```

**Important note for the implementer:** The KEYCODES dict above is a starting point. The exact codes need to be cross-referenced against the web configurator's `TEX.KEYCODE` object in `tex.pretty.js` (lines 1148-1363) and the existing repo's `shinobi.py` key declarations. Some TEX-specific codes (mouse buttons, media, trackpoint speed) use non-standard HID values. The mouse button codes in particular need verification — the web configurator uses `G9`/`G10`/`G11` (0xC8/0xC9/0xCA in TEX.KEYCODE) while the existing repo uses 0xC800/0xC900/0xCA00 (code field includes the layer byte). Reconcile these during implementation by testing against the web configurator output.

- [ ] **Step 4: Run tests to verify they pass**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_keycode.py -v`

Expected: All tests PASS. If any code values are wrong, cross-reference `tex.pretty.js` lines 1148-1363 and fix.

- [ ] **Step 5: Run ruff and mypy**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv run ruff check src/tex_config/keycode.py
uv run ruff format src/tex_config/keycode.py
uv run mypy src/tex_config/keycode.py
```

Expected: No errors.

- [ ] **Step 6: Commit**

```bash
git add src/tex_config/keycode.py tests/test_keycode.py
git commit -m "feat: add USB HID keycode registry with char-to-key mapping"
```

---

## Task 3: Keyboard Model Infrastructure + Shinobi

**Files:**
- Create: `src/tex_config/keyboards/__init__.py`
- Create: `src/tex_config/keyboards/shinobi.py`
- Create: `tests/test_keyboards.py`

- [ ] **Step 1: Write failing tests for keyboard model**

Create `tests/test_keyboards.py`:

```python
from tex_config.keyboards import KEYBOARDS, KeyboardModel


def test_shinobi_registered():
    assert "shinobi" in KEYBOARDS


def test_shinobi_is_keyboard_model():
    model = KEYBOARDS["shinobi"]
    assert isinstance(model, KeyboardModel)


def test_shinobi_supported_layouts():
    model = KEYBOARDS["shinobi"]
    assert "ansi" in model.supported_layouts
    assert "iso" in model.supported_layouts
    assert "jis" in model.supported_layouts


def test_shinobi_has_matrix_positions():
    model = KEYBOARDS["shinobi"]
    matrix = model.matrix
    # Capslock is at matrix position (5,4) → 5*8+4 = 44 = 0x2C
    assert matrix["capslock"] == 0x2C
    # Left control at (0,0) → 0
    assert matrix["left_control"] == 0x00
    # Space at (3,0) → 24 = 0x18
    assert matrix["spacebar"] == 0x18


def test_shinobi_default_fn1_keys():
    model = KEYBOARDS["shinobi"]
    defaults = model.get_defaults("ansi")
    # Default profile 1 FN1 keys include middle_mouse at position (8,6)
    fn1_positions = defaults.fn_positions.get("fn1", [])
    assert len(fn1_positions) >= 2  # At least 2 FN1 keys by default


def test_shinobi_default_key_assignments():
    model = KEYBOARDS["shinobi"]
    defaults = model.get_defaults("ansi")
    # Verify a known default: profile 1, the 'a' key on normal layer is 'a'
    # (i.e., no remap — it maps to itself)
    assert defaults.key_assignments == {}  # No overrides in default — all keys are identity


def test_shinobi_default_fn1_layer():
    model = KEYBOARDS["shinobi"]
    defaults = model.get_defaults("ansi")
    # FN1 layer has default bindings from web configurator
    fn1 = defaults.fn1_defaults
    # left/down/right arrows get media controls on FN1
    assert fn1.get("left_arrow") == "prev_track"
    assert fn1.get("down_arrow") == "play_pause"
    assert fn1.get("right_arrow") == "next_track"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_keyboards.py -v`

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement keyboard model infrastructure**

Create `src/tex_config/keyboards/__init__.py`:

```python
"""Keyboard model definitions and registry.

Each keyboard model defines its physical layout, matrix positions,
and default key assignments. Models are registered in KEYBOARDS
for lookup by name from config files.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class LayoutDefaults:
    """Default configuration for a specific keyboard layout (e.g., ANSI).

    key_assignments: overrides from identity mapping {(key_name, layer): target_name}
        Only keys that differ from identity need to be listed.
    fn_positions: default FN key matrix positions {"fn1": [pos1, pos2], ...}
    fn1_defaults: default FN1 layer key bindings {source_name: target_name}
    """

    key_assignments: dict[tuple[str, str], str] = field(default_factory=dict)
    fn_positions: dict[str, list[int]] = field(default_factory=dict)
    fn1_defaults: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class KeyboardModel:
    """Hardware keyboard model definition."""

    name: str
    supported_layouts: list[str]
    matrix: dict[str, int]  # key_name → col*8+row
    available_keys: list[str]
    _defaults: dict[str, LayoutDefaults] = field(default_factory=dict)

    def get_defaults(self, layout: str) -> LayoutDefaults:
        """Get default configuration for a layout. Raises KeyError if unsupported."""
        if layout not in self.supported_layouts:
            raise KeyError(f"{self.name} does not support layout {layout!r}")
        return self._defaults.get(layout, LayoutDefaults())


KEYBOARDS: dict[str, KeyboardModel] = {}


def register_keyboard(model: KeyboardModel) -> None:
    """Register a keyboard model for lookup by name."""
    KEYBOARDS[model.name] = model
```

- [ ] **Step 4: Implement Shinobi keyboard model**

Create `src/tex_config/keyboards/shinobi.py`:

The Shinobi key declarations and matrix positions must be extracted from two sources:
1. `tex.pretty.js` lines 1364-1439 — the `TEX.LAYOUT.yoda.ansi.profile1` arrays contain `colRow` arrays mapping each key to its `"col,row"` matrix position
2. `tex_yoda_2_configurator/src/TexConfig/shinobi.py` — the `keyDeclarations` list contains `TexConfKeyDecl(name, code, fn_byte, bindable)` where `fn_byte` is the matrix position byte

```python
"""TEX Shinobi keyboard model definition.

Matrix positions and defaults sourced from the TEX web configurator
(TEX.LAYOUT.yoda.ansi) and cross-referenced with garzoc/tex_yoda_2_configurator.
"""

from tex_config.keyboards import KeyboardModel, LayoutDefaults, register_keyboard

# Matrix positions: key_name → col*8+row
# Derived from TEX.LAYOUT.yoda.ansi colRow arrays and verified against
# the existing open-source repo's TexConfKeyDecl fn bytes.
SHINOBI_MATRIX: dict[str, int] = {
    # Bottom row (row 0): trackpoint buttons + bottom row + nav cluster bottom
    "left_control": 0x00,   # colRow "0,0"
    "left_win": 0x08,       # colRow "1,0"
    "left_alt": 0x10,       # colRow "2,0"
    "spacebar": 0x18,       # colRow "3,0"
    "right_alt": 0x20,      # colRow "4,0"
    "application": 0x28,    # colRow "5,0"
    # NOTE: position "6,0" is used for an extra key in profile2/3 bottom row
    "right_control": 0x38,  # colRow "7,0"
    # Row 1: z-row second half + shift right half
    "b": 0x01,              # colRow "0,1"
    "n": 0x09,              # colRow "1,1"
    "m": 0x11,              # colRow "2,1"
    "comma": 0x19,          # colRow "3,1"
    "period": 0x21,         # colRow "4,1"
    "slash": 0x29,          # colRow "5,1"
    "right_shift": 0x31,    # colRow "6,1"
    # Row 2: enter + apostrophe + shift-left + z-row first half
    "apostrophe": 0x02,     # colRow "0,2"
    "enter": 0x0A,          # colRow "1,2"
    "left_shift": 0x12,     # colRow "2,2"
    "z": 0x22,              # colRow "4,2"
    "x": 0x2A,              # colRow "5,2"
    "c": 0x32,              # colRow "6,2"
    "v": 0x3A,              # colRow "7,2"
    # Row 3: d-row + semicolon
    "d": 0x03,              # colRow "0,3"
    "f": 0x0B,              # colRow "1,3"
    "g": 0x13,              # colRow "2,3"
    "h": 0x1B,              # colRow "3,3"
    "j": 0x23,              # colRow "4,3"
    "k": 0x2B,              # colRow "5,3"
    "l": 0x33,              # colRow "6,3"
    "semicolon": 0x3B,      # colRow "7,3"
    # Row 4: capslock + a-row + o/p/brackets
    "o": 0x04,              # colRow "0,4"
    "p": 0x0C,              # colRow "1,4"
    "left_bracket": 0x14,   # colRow "2,4"
    "right_bracket": 0x1C,  # colRow "3,4"
    "backslash": 0x24,      # colRow "4,4"
    "capslock": 0x2C,       # colRow "5,4"
    "a": 0x34,              # colRow "6,4"
    "s": 0x3C,              # colRow "7,4"
    # Row 5: q-row
    "q": 0x05,              # colRow "0,5"
    "w": 0x0D,              # colRow "1,5"
    "e": 0x15,              # colRow "2,5"
    "r": 0x1D,              # colRow "3,5"
    "t": 0x25,              # colRow "4,5"
    "y": 0x2D,              # colRow "5,5"
    "u": 0x35,              # colRow "6,5"
    "i": 0x3D,              # colRow "7,5"
    # Row 6: tab + 8/9/0/-/=/backspace
    "8": 0x06,              # colRow "0,6"
    "9": 0x0E,              # colRow "1,6"
    "0": 0x16,              # colRow "2,6"
    "minus": 0x1E,          # colRow "3,6"
    "equal": 0x26,          # colRow "4,6"
    "backspace": 0x36,      # colRow "6,6"
    "tab": 0x3E,            # colRow "7,6"
    # Row 7: number row first half + grave
    "grave": 0x07,          # colRow "0,7"
    "1": 0x0F,              # colRow "1,7"
    "2": 0x17,              # colRow "2,7"
    "3": 0x1F,              # colRow "3,7"
    "4": 0x27,              # colRow "4,7"
    "5": 0x2F,              # colRow "5,7"
    "6": 0x37,              # colRow "6,7"
    "7": 0x3F,              # colRow "7,7"
    # Extended rows (function keys, nav cluster, trackpoint)
    "escape": 0x44,         # colRow "8,4" (Esc is in the plus-size row)
    "f1": 0x43,             # colRow "8,3"
    "f2": 0x42,             # colRow "8,2"
    "f3": 0x41,             # colRow "8,1"
    "f4": 0x40,             # colRow "8,0"
    "mouse_left": 0x45,     # colRow "8,5" (G9 - trackpoint left button)  # VERIFY
    "mouse_middle": 0x46,   # colRow "8,6" (G10 - trackpoint middle/FN)
    "mouse_right": 0x47,    # colRow "8,7" (G11 - trackpoint right button) # VERIFY
    "f5": 0x4F,             # colRow "9,7"
    "f6": 0x4E,             # colRow "9,6"
    "f7": 0x57,             # colRow "10,7"
    "f8": 0x56,             # colRow "10,6"
    "f9": 0x55,             # colRow "10,5"
    "f10": 0x54,            # colRow "10,4"
    "f11": 0x53,            # colRow "10,3"
    "delete": 0x52,         # colRow "10,2"
    "end": 0x51,            # colRow "10,1"
    "page_down": 0x50,      # colRow "10,0"
    "left_arrow": 0x5A,     # colRow "11,2" # VERIFY
    "down_arrow": 0x59,     # colRow "11,1"
    "right_arrow": 0x58,    # colRow "11,0"
    "home": 0x5C,           # colRow "11,4"
    "page_up": 0x5B,        # colRow "11,3"
    "insert": 0x5D,         # colRow "11,5"
    "scroll_lock": 0x5F,    # colRow "11,7"
    "pause": 0x5E,          # colRow "11,6"
    "f12": 0x63,            # colRow "12,3"
    "print_screen": 0x64,   # colRow "12,4"
    "mute": 0x65,           # colRow "12,5" # VERIFY — this is in the Esc row
    "vol_down": 0x66,       # colRow "12,6"
    "vol_up": 0x67,         # colRow "12,7"
    "up_arrow": 0x61,       # colRow "12,1"
    "web_back": 0x62,       # colRow "12,2"
    "web_forward": 0x60,    # colRow "12,0"
}

# Default FN1 layer bindings for the Shinobi (from TEX.LAYOUT.yoda.ansi.profile1 hexFn arrays)
_SHINOBI_FN1_DEFAULTS: dict[str, str] = {
    "left_arrow": "prev_track",
    "down_arrow": "play_pause",
    "right_arrow": "next_track",
    "up_arrow": "stop",
    # Speed controls on number row (FN1 layer)
    "1": "speed1",
    "2": "speed2",
    "3": "speed3",
    "4": "speed4",
    "5": "speed5",
    "6": "speed6",
    "7": "speed7",
    "8": "speed8",
    "9": "speed9",
}

_SHINOBI_ANSI_DEFAULTS = LayoutDefaults(
    key_assignments={},  # No overrides — all keys map to themselves by default
    fn_positions={
        # Profile 1 default: FN1 on left_control position (0,0) and mouse_middle (8,6)
        "fn1": [SHINOBI_MATRIX["left_control"], SHINOBI_MATRIX["mouse_middle"]],
    },
    fn1_defaults=_SHINOBI_FN1_DEFAULTS,
)

SHINOBI = KeyboardModel(
    name="shinobi",
    supported_layouts=["ansi", "iso", "jis"],
    matrix=SHINOBI_MATRIX,
    available_keys=list(SHINOBI_MATRIX.keys()),
    _defaults={"ansi": _SHINOBI_ANSI_DEFAULTS},
)

register_keyboard(SHINOBI)
```

**Critical note for implementer:** The matrix positions above are extracted from `colRow` arrays in `tex.pretty.js` using the formula `col*8+row`. Several positions are marked `# VERIFY` — these should be cross-checked against `tex_yoda_2_configurator/src/TexConfig/shinobi.py` `keyDeclarations` list where the third field (`fn` byte) is the same matrix position byte. If any conflict, trust the web configurator `colRow` values since they're the authoritative source the official tool uses.

The FN1 default positions vary between profiles in the web configurator:
- Profile 1: FN1 keys at positions `(0,0)` and `(8,6)` — left_control and mouse_middle
- Profile 2 & 3: FN1 keys at positions `(6,0)` and `(8,6)` — a bottom-row key and mouse_middle

This per-profile default distinction needs to be handled in the resolver, not hardcoded here. Store the profile-1 defaults here; the resolver will know about the profile 2/3 variations.

- [ ] **Step 4: Run tests to verify they pass**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_keyboards.py -v`

Expected: All tests PASS.

- [ ] **Step 5: Run ruff and mypy**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv run ruff check src/tex_config/keyboards/ --fix
uv run ruff format src/tex_config/keyboards/
uv run mypy src/tex_config/keyboards/
```

Expected: No errors.

- [ ] **Step 6: Commit**

```bash
git add src/tex_config/keyboards/ tests/test_keyboards.py
git commit -m "feat: add keyboard model infrastructure and Shinobi definition"
```

---

## Task 4: Pydantic Config Models

**Files:**
- Create: `src/tex_config/models.py`
- Create: `tests/test_models.py`

- [ ] **Step 1: Write failing tests for config models**

Create `tests/test_models.py`:

```python
import pytest
import yaml

from tex_config.models import Config, MacroConfig, MacroStep, ProfileConfig


def test_minimal_config():
    cfg = Config(keyboard="shinobi")
    assert cfg.keyboard == "shinobi"
    assert cfg.layout == "ansi"
    assert cfg.profiles == {}
    assert cfg.macros == {}


def test_config_with_profile():
    cfg = Config(
        keyboard="shinobi",
        profiles={
            1: ProfileConfig(
                layers={"normal": {"capslock": "left_control"}},
            ),
        },
    )
    assert cfg.profiles[1].layers["normal"]["capslock"] == "left_control"


def test_config_with_fn_keys():
    cfg = Config(
        keyboard="shinobi",
        profiles={
            1: ProfileConfig(
                fn_keys={"fn1": ["right_alt", "mouse_middle"]},
            ),
        },
    )
    assert cfg.profiles[1].fn_keys["fn1"] == ["right_alt", "mouse_middle"]


def test_invalid_profile_number():
    with pytest.raises(ValueError, match="Profile numbers must be 1, 2, or 3"):
        Config(keyboard="shinobi", profiles={4: ProfileConfig()})


def test_invalid_profile_number_zero():
    with pytest.raises(ValueError, match="Profile numbers must be 1, 2, or 3"):
        Config(keyboard="shinobi", profiles={0: ProfileConfig()})


def test_invalid_layer_name():
    with pytest.raises(ValueError, match="Invalid layer name"):
        Config(
            keyboard="shinobi",
            profiles={1: ProfileConfig(layers={"bad_layer": {"a": "b"}})},
        )


def test_invalid_fn_key_layer_name():
    with pytest.raises(ValueError, match="Invalid FN layer name"):
        Config(
            keyboard="shinobi",
            profiles={1: ProfileConfig(fn_keys={"fn4": ["a"]})},
        )


def test_fn_keys_max_four():
    with pytest.raises(ValueError, match="Maximum 4 FN keys"):
        Config(
            keyboard="shinobi",
            profiles={
                1: ProfileConfig(
                    fn_keys={"fn1": ["a", "b", "c", "d", "e"]},
                ),
            },
        )


def test_invalid_macro_number():
    with pytest.raises(ValueError, match="Macro numbers must be 1-12"):
        Config(keyboard="shinobi", macros={13: MacroConfig(text="hello")})


def test_invalid_macro_number_zero():
    with pytest.raises(ValueError, match="Macro numbers must be 1-12"):
        Config(keyboard="shinobi", macros={0: MacroConfig(text="hello")})


def test_macro_text_and_steps_exclusive():
    with pytest.raises(ValueError, match="mutually exclusive"):
        MacroConfig(
            text="hello",
            steps=[MacroStep(press="a")],
        )


def test_macro_needs_text_or_steps():
    with pytest.raises(ValueError, match="must have either"):
        MacroConfig()


def test_macro_step_needs_press_or_release():
    with pytest.raises(ValueError, match="exactly one of"):
        MacroStep()


def test_macro_step_not_both_press_and_release():
    with pytest.raises(ValueError, match="exactly one of"):
        MacroStep(press="a", release="b")


def test_macro_with_text():
    macro = MacroConfig(text="Hello")
    assert macro.text == "Hello"
    assert macro.steps is None


def test_macro_with_steps():
    macro = MacroConfig(
        steps=[
            MacroStep(press="left_control"),
            MacroStep(press="c", delay_ms=100),
            MacroStep(release="c"),
            MacroStep(release="left_control"),
        ],
    )
    assert len(macro.steps) == 4
    assert macro.steps[1].delay_ms == 100


def test_macro_step_default_delay():
    step = MacroStep(press="a")
    assert step.delay_ms == 50


def test_config_from_yaml():
    yaml_str = """
keyboard: shinobi
layout: ansi
profiles:
  1:
    layers:
      normal:
        capslock: left_control
macros:
  1:
    text: "Hello"
"""
    data = yaml.safe_load(yaml_str)
    cfg = Config(**data)
    assert cfg.profiles[1].layers["normal"]["capslock"] == "left_control"
    assert cfg.macros[1].text == "Hello"


def test_json_schema_export():
    schema = Config.model_json_schema()
    assert schema["type"] == "object"
    assert "keyboard" in schema["properties"]
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_models.py -v`

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement Pydantic models**

Create `src/tex_config/models.py`:

```python
"""Pydantic models for TEX keyboard configuration files.

These models define the schema for YAML/JSON config files.
Validation rules are enforced here; resolution against
keyboard defaults happens in resolver.py.
"""

from pydantic import BaseModel, model_validator
from typing import Self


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
            raise ValueError("Each macro step must have exactly one of 'press' or 'release', not both or neither")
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
                    f"Invalid layer name {name!r}. Must be one of: {', '.join(sorted(VALID_LAYERS))}"
                )
        for name in self.fn_keys:
            if name not in VALID_FN_LAYERS:
                raise ValueError(
                    f"Invalid FN layer name {name!r}. Must be one of: {', '.join(sorted(VALID_FN_LAYERS))}"
                )
        for name, keys in self.fn_keys.items():
            if len(keys) > 4:
                raise ValueError(f"Maximum 4 FN keys per layer, got {len(keys)} for {name}")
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_models.py -v`

Expected: All tests PASS.

- [ ] **Step 5: Run ruff and mypy**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv run ruff check src/tex_config/models.py --fix
uv run ruff format src/tex_config/models.py
uv run mypy src/tex_config/models.py
```

Expected: No errors.

- [ ] **Step 6: Commit**

```bash
git add src/tex_config/models.py tests/test_models.py
git commit -m "feat: add Pydantic config models with validation"
```

---

## Task 5: Config Resolver

**Files:**
- Create: `src/tex_config/resolver.py`
- Create: `tests/test_resolver.py`

- [ ] **Step 1: Write failing tests for resolver**

Create `tests/test_resolver.py`:

```python
import pytest

from tex_config.keycode import name_to_code
from tex_config.models import Config, MacroConfig, MacroStep, ProfileConfig
from tex_config.resolver import ResolvedConfig, ResolvedMacroStep, resolve


def test_resolve_empty_config():
    cfg = Config(keyboard="shinobi")
    resolved = resolve(cfg)
    assert isinstance(resolved, ResolvedConfig)
    assert len(resolved.profiles) == 3  # Always 3 profiles


def test_resolve_empty_config_has_default_fn_positions():
    cfg = Config(keyboard="shinobi")
    resolved = resolve(cfg)
    # Profile 1 should have default FN1 positions
    p1 = resolved.profiles[0]
    assert "fn1" in p1.fn_positions
    assert len(p1.fn_positions["fn1"]) >= 2


def test_resolve_key_remap():
    cfg = Config(
        keyboard="shinobi",
        profiles={
            1: ProfileConfig(layers={"normal": {"capslock": "left_control"}}),
        },
    )
    resolved = resolve(cfg)
    p1 = resolved.profiles[0]
    # Should have a key change: capslock code → left_control code
    capslock_code = name_to_code("capslock")
    left_ctrl_code = name_to_code("left_control")
    assert p1.key_changes[(capslock_code, 0)] == left_ctrl_code


def test_resolve_fn_layer_remap():
    cfg = Config(
        keyboard="shinobi",
        profiles={
            1: ProfileConfig(layers={"fn1": {"escape": "grave"}}),
        },
    )
    resolved = resolve(cfg)
    p1 = resolved.profiles[0]
    esc_code = name_to_code("escape")
    grave_code = name_to_code("grave")
    # FN1 layer = 1
    assert p1.key_changes[(esc_code, 1)] == grave_code


def test_resolve_fn_keys_override():
    cfg = Config(
        keyboard="shinobi",
        profiles={
            1: ProfileConfig(fn_keys={"fn1": ["capslock", "right_shift"]}),
        },
    )
    resolved = resolve(cfg)
    p1 = resolved.profiles[0]
    # FN1 positions should be the matrix positions of capslock and right_shift
    from tex_config.keyboards import KEYBOARDS

    model = KEYBOARDS["shinobi"]
    assert p1.fn_positions["fn1"] == [
        model.matrix["capslock"],
        model.matrix["right_shift"],
    ]


def test_resolve_macro_text_expansion():
    cfg = Config(
        keyboard="shinobi",
        macros={1: MacroConfig(text="Hi")},
    )
    resolved = resolve(cfg)
    macro = resolved.macros[0]  # 0-indexed internally

    # "H" = shift+h, "i" = just i
    # Expected: press shift, press h, release h, release shift, press i, release i
    assert len(macro) == 6
    assert macro[0] == ResolvedMacroStep(keycode=name_to_code("left_shift"), press=True, delay_ms=50)
    assert macro[1] == ResolvedMacroStep(keycode=name_to_code("h"), press=True, delay_ms=50)
    assert macro[2] == ResolvedMacroStep(keycode=name_to_code("h"), press=False, delay_ms=50)
    assert macro[3] == ResolvedMacroStep(keycode=name_to_code("left_shift"), press=False, delay_ms=50)
    assert macro[4] == ResolvedMacroStep(keycode=name_to_code("i"), press=True, delay_ms=50)
    assert macro[5] == ResolvedMacroStep(keycode=name_to_code("i"), press=False, delay_ms=50)


def test_resolve_macro_text_custom_delay():
    cfg = Config(
        keyboard="shinobi",
        macros={1: MacroConfig(text="ab", delay_ms=30)},
    )
    resolved = resolve(cfg)
    macro = resolved.macros[0]
    assert all(step.delay_ms == 30 for step in macro)


def test_resolve_macro_explicit_steps():
    cfg = Config(
        keyboard="shinobi",
        macros={
            1: MacroConfig(
                steps=[
                    MacroStep(press="left_control"),
                    MacroStep(press="c", delay_ms=100),
                    MacroStep(release="c"),
                    MacroStep(release="left_control"),
                ],
            ),
        },
    )
    resolved = resolve(cfg)
    macro = resolved.macros[0]
    assert len(macro) == 4
    assert macro[0] == ResolvedMacroStep(keycode=name_to_code("left_control"), press=True, delay_ms=50)
    assert macro[1] == ResolvedMacroStep(keycode=name_to_code("c"), press=True, delay_ms=100)
    assert macro[2] == ResolvedMacroStep(keycode=name_to_code("c"), press=False, delay_ms=50)
    assert macro[3] == ResolvedMacroStep(keycode=name_to_code("left_control"), press=False, delay_ms=50)


def test_resolve_unspecified_profiles_get_defaults():
    cfg = Config(
        keyboard="shinobi",
        profiles={1: ProfileConfig(layers={"normal": {"capslock": "left_control"}})},
    )
    resolved = resolve(cfg)
    # Profile 2 and 3 should have no key changes (just defaults)
    assert resolved.profiles[1].key_changes == {}
    assert resolved.profiles[2].key_changes == {}


def test_resolve_macro_text_unsupported_char():
    cfg = Config(
        keyboard="shinobi",
        macros={1: MacroConfig(text="café")},
    )
    with pytest.raises(ValueError, match="Cannot map character"):
        resolve(cfg)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_resolver.py -v`

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement the resolver**

Create `src/tex_config/resolver.py`:

```python
"""Config resolver: merges user overrides with keyboard defaults.

Takes a validated Config and produces a ResolvedConfig containing
only numeric keycodes, layer indices, and matrix positions —
ready for the binary encoder.
"""

from dataclasses import dataclass, field

from tex_config.keycode import char_to_key, name_to_code
from tex_config.keyboards import KEYBOARDS
from tex_config.models import Config, MacroConfig

LAYER_INDEX = {"normal": 0, "fn1": 1, "fn2": 2, "fn3": 3}


@dataclass(frozen=True)
class ResolvedMacroStep:
    """A single resolved macro event."""

    keycode: int
    press: bool  # True = press (0x3c), False = release (0x5c)
    delay_ms: int


@dataclass
class ResolvedProfile:
    """Resolved profile data ready for binary encoding."""

    # {(source_keycode, layer_index): target_keycode}
    key_changes: dict[tuple[int, int], int] = field(default_factory=dict)
    # {"fn1": [matrix_pos_byte, ...], "fn2": [...], ...}
    fn_positions: dict[str, list[int]] = field(default_factory=dict)


@dataclass
class ResolvedConfig:
    """Fully resolved configuration ready for binary encoding."""

    profiles: list[ResolvedProfile] = field(default_factory=list)
    # macros indexed 0-11, each is a list of ResolvedMacroStep
    macros: dict[int, list[ResolvedMacroStep]] = field(default_factory=dict)


def _expand_macro_text(text: str, delay_ms: int) -> list[ResolvedMacroStep]:
    """Expand a text string into press/release macro steps."""
    steps: list[ResolvedMacroStep] = []
    for char in text:
        key_name, needs_shift = char_to_key(char)
        keycode = name_to_code(key_name)
        if needs_shift:
            shift_code = name_to_code("left_shift")
            steps.append(ResolvedMacroStep(keycode=shift_code, press=True, delay_ms=delay_ms))
            steps.append(ResolvedMacroStep(keycode=keycode, press=True, delay_ms=delay_ms))
            steps.append(ResolvedMacroStep(keycode=keycode, press=False, delay_ms=delay_ms))
            steps.append(ResolvedMacroStep(keycode=shift_code, press=False, delay_ms=delay_ms))
        else:
            steps.append(ResolvedMacroStep(keycode=keycode, press=True, delay_ms=delay_ms))
            steps.append(ResolvedMacroStep(keycode=keycode, press=False, delay_ms=delay_ms))
    return steps


def _resolve_macro(macro: MacroConfig) -> list[ResolvedMacroStep]:
    """Resolve a single macro config into steps."""
    if macro.text is not None:
        return _expand_macro_text(macro.text, macro.delay_ms)

    assert macro.steps is not None
    steps: list[ResolvedMacroStep] = []
    for step in macro.steps:
        if step.press is not None:
            keycode = name_to_code(step.press)
            steps.append(ResolvedMacroStep(keycode=keycode, press=True, delay_ms=step.delay_ms))
        else:
            assert step.release is not None
            keycode = name_to_code(step.release)
            steps.append(ResolvedMacroStep(keycode=keycode, press=False, delay_ms=step.delay_ms))
    return steps


def resolve(config: Config) -> ResolvedConfig:
    """Resolve a validated Config against keyboard defaults into a ResolvedConfig."""
    model = KEYBOARDS[config.keyboard]
    defaults = model.get_defaults(config.layout)

    resolved = ResolvedConfig()

    # Resolve 3 profiles (always exactly 3)
    for profile_num in range(1, 4):
        profile_config = config.profiles.get(profile_num)
        rp = ResolvedProfile()

        if profile_config is not None:
            # Resolve key layer overrides
            for layer_name, remaps in profile_config.layers.items():
                layer_idx = LAYER_INDEX[layer_name]
                for source_name, target_name in remaps.items():
                    source_code = name_to_code(source_name)
                    target_code = name_to_code(target_name)
                    rp.key_changes[(source_code, layer_idx)] = target_code

            # Resolve FN key positions (overrides defaults entirely)
            for fn_name, key_names in profile_config.fn_keys.items():
                rp.fn_positions[fn_name] = [model.matrix[k] for k in key_names]

        # Apply default FN positions for FN layers not overridden by user
        for fn_name, default_positions in defaults.fn_positions.items():
            if fn_name not in rp.fn_positions:
                rp.fn_positions[fn_name] = list(default_positions)

        resolved.profiles.append(rp)

    # Resolve macros (0-indexed internally, 1-indexed in config)
    for macro_num, macro_config in config.macros.items():
        resolved.macros[macro_num - 1] = _resolve_macro(macro_config)

    return resolved
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_resolver.py -v`

Expected: All tests PASS.

- [ ] **Step 5: Run ruff and mypy**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv run ruff check src/tex_config/resolver.py --fix
uv run ruff format src/tex_config/resolver.py
uv run mypy src/tex_config/resolver.py
```

Expected: No errors.

- [ ] **Step 6: Commit**

```bash
git add src/tex_config/resolver.py tests/test_resolver.py
git commit -m "feat: add config resolver with macro text expansion"
```

---

## Task 6: Binary Encoder

**Files:**
- Create: `src/tex_config/binary.py`
- Create: `tests/test_binary.py`
- Create: `tests/fixtures/` (copy existing `.tex` files)

- [ ] **Step 1: Copy test fixtures from web configurator captures**

```bash
mkdir -p /home/james.ferguson/src/shinobi/tests/fixtures
cp /home/james.ferguson/src/shinobi/default.tex /home/james.ferguson/src/shinobi/tests/fixtures/shinobi-default.tex
cp /home/james.ferguson/src/shinobi/caps2ctrl.tex /home/james.ferguson/src/shinobi/tests/fixtures/shinobi-caps2ctrl.tex
cp /home/james.ferguson/src/shinobi/combo.tex /home/james.ferguson/src/shinobi/tests/fixtures/shinobi-combo.tex
```

- [ ] **Step 2: Write failing tests for binary encoder**

Create `tests/test_binary.py`:

```python
from pathlib import Path

from tex_config.binary import encode
from tex_config.keycode import name_to_code
from tex_config.resolver import ResolvedConfig, ResolvedMacroStep, ResolvedProfile

FIXTURES = Path(__file__).parent / "fixtures"


def test_encode_returns_bytes():
    resolved = ResolvedConfig(
        profiles=[ResolvedProfile() for _ in range(3)],
    )
    result = encode(resolved)
    assert isinstance(result, bytes)


def test_encode_starts_with_cyfi_magic():
    resolved = ResolvedConfig(
        profiles=[ResolvedProfile() for _ in range(3)],
    )
    result = encode(resolved)
    assert result[:4] == b"CYFI"


def test_encode_default_shinobi_matches_fixture():
    """Encode a default Shinobi config and compare against web configurator output."""
    # Build the same resolved config that the web configurator produces for defaults:
    # Profile 1: FN1 at positions (0,0)=0x00 and (8,6)=0x46
    # Profile 2 & 3: FN1 at positions (6,0)=0x30 and (8,6)=0x46
    p1 = ResolvedProfile(fn_positions={"fn1": [0x00, 0x46]})
    p2 = ResolvedProfile(fn_positions={"fn1": [0x30, 0x46]})
    p3 = ResolvedProfile(fn_positions={"fn1": [0x30, 0x46]})
    resolved = ResolvedConfig(profiles=[p1, p2, p3])

    result = encode(resolved)
    expected = (FIXTURES / "shinobi-default.tex").read_bytes()
    assert result == expected, (
        f"Binary mismatch. Got {len(result)} bytes, expected {len(expected)}. "
        f"First diff at byte {_first_diff(result, expected)}"
    )


def test_encode_caps2ctrl_matches_fixture():
    """CapsLock→Ctrl remap in profile 1."""
    capslock = name_to_code("capslock")
    left_ctrl = name_to_code("left_control")

    p1 = ResolvedProfile(
        key_changes={(capslock, 0): left_ctrl},
        fn_positions={"fn1": [0x00, 0x46]},
    )
    p2 = ResolvedProfile(fn_positions={"fn1": [0x30, 0x46]})
    p3 = ResolvedProfile(fn_positions={"fn1": [0x30, 0x46]})
    resolved = ResolvedConfig(profiles=[p1, p2, p3])

    result = encode(resolved)
    expected = (FIXTURES / "shinobi-caps2ctrl.tex").read_bytes()
    assert result == expected, (
        f"Binary mismatch at byte {_first_diff(result, expected)}"
    )


def _first_diff(a: bytes, b: bytes) -> int | None:
    """Find the first byte position where two byte strings differ."""
    for i in range(min(len(a), len(b))):
        if a[i] != b[i]:
            return i
    if len(a) != len(b):
        return min(len(a), len(b))
    return None
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_binary.py -v`

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 4: Implement binary encoder**

Create `src/tex_config/binary.py`:

```python
"""CYFI binary encoder for TEX keyboard firmware configuration.

Takes a ResolvedConfig and produces the .TEX binary format:
- CYFI header with entry count
- Index table with profile and macro section offsets
- Profile data sections (key mapping + FN position records)
- Macro data sections (640-byte fixed slots)
- 0xFF padding
"""

import struct
from tex_config.resolver import ResolvedConfig, ResolvedMacroStep, ResolvedProfile

CYFI_MAGIC = b"CYFI"
RECORD_SIZE = 8
MACRO_SLOT_SIZE = 640
MACRO_OP_PRESS = 0x3C
MACRO_OP_RELEASE = 0x5C
MACRO_OP_END = 0xFC
MACRO_SEPARATOR = bytes([0x80, 0x00])
MACRO_TERMINATOR = bytes([0x00, MACRO_OP_END, 0xC8, 0x00])

# The web configurator always writes this record as the first entry
# for each profile. It corresponds to the "10":"10" workaround in the
# GENERATE data — a key mapping record with zeroed key and value.
_PROFILE_PREAMBLE = bytes([0x02, 0x20, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])
_PROFILE_TERMINATOR = bytes(8)

FN_LAYER_CODES = {"fn1": 0x94, "fn2": 0x95, "fn3": 0x96, "fntp": 0x97}


def _encode_key_mapping(source_code: int, layer: int, target_code: int) -> bytes:
    """Encode a single key mapping record (8 bytes)."""
    return struct.pack("<BBBBHBB", 0x02, 0x20, source_code, layer, target_code, 0, 0)


def _encode_fn_positions(fn_layer: str, positions: list[int]) -> bytes:
    """Encode an FN position record (8 bytes)."""
    code = FN_LAYER_CODES[fn_layer]
    count = len(positions)
    # Pad to 4 positions with 0xFF
    pos_bytes = positions + [0xFF] * (4 - count)
    return struct.pack("<BBBB4B", 0x02, code, count, 0x00, *pos_bytes[:4])


def _encode_profile(profile: ResolvedProfile) -> bytes:
    """Encode a single profile's data section."""
    data = bytearray()

    # Preamble record (the "10":"10" workaround)
    data.extend(_PROFILE_PREAMBLE)

    # Key mapping records, sorted by (layer, source_code) for deterministic output
    for (source_code, layer), target_code in sorted(profile.key_changes.items()):
        data.extend(_encode_key_mapping(source_code, layer, target_code))

    # FN position records, sorted by layer name
    for fn_layer in sorted(profile.fn_positions.keys()):
        positions = profile.fn_positions[fn_layer]
        if positions:
            data.extend(_encode_fn_positions(fn_layer, positions))

    # Profile terminator
    data.extend(_PROFILE_TERMINATOR)

    return bytes(data)


def _encode_macro(steps: list[ResolvedMacroStep]) -> bytes:
    """Encode a single macro into a 640-byte slot."""
    data = bytearray()

    for i, step in enumerate(steps):
        op = MACRO_OP_PRESS if step.press else MACRO_OP_RELEASE
        record = struct.pack("<BBH", step.keycode, op, step.delay_ms)
        if i > 0:
            data.extend(MACRO_SEPARATOR)
        data.extend(record)

    # Terminator
    if data:
        data.extend(MACRO_TERMINATOR)

    # Pad to slot size with 0xFF
    data.extend(bytes([0xFF] * (MACRO_SLOT_SIZE - len(data))))
    return bytes(data)


def encode(resolved: ResolvedConfig) -> bytes:
    """Encode a ResolvedConfig into CYFI binary format."""
    # Phase 1: encode all sections to determine sizes and offsets
    profile_sections = [_encode_profile(p) for p in resolved.profiles]
    macro_sections: dict[int, bytes] = {}
    for macro_idx, steps in resolved.macros.items():
        macro_sections[macro_idx] = _encode_macro(steps)

    # Build index entries
    # Each profile gets one index entry; each macro gets one per profile (macro data
    # is duplicated across profiles in the web configurator format)
    num_profiles = 3
    active_macros = sorted(macro_sections.keys())

    # Count total index entries
    num_entries = num_profiles
    if active_macros:
        num_entries += len(active_macros) * num_profiles

    # Header size: 4 (magic) + 2 (reserved) + 2 (count) + num_entries * 8
    header_size = 8 + num_entries * RECORD_SIZE

    # Compute profile offsets
    profile_offsets: list[int] = []
    offset = header_size
    for section in profile_sections:
        profile_offsets.append(offset)
        offset += len(section)

    # Compute macro offsets (macros are stored per-profile in order)
    macro_offsets: list[tuple[int, int, int]] = []  # (profile_idx, macro_idx, offset)
    for profile_idx in range(num_profiles):
        for macro_idx in active_macros:
            macro_offsets.append((profile_idx, macro_idx, offset))
            offset += MACRO_SLOT_SIZE

    # Phase 2: build the binary
    output = bytearray()

    # Header
    output.extend(CYFI_MAGIC)
    output.extend(struct.pack("<HH", 0, num_entries))

    # Index: profile entries
    for i in range(num_profiles):
        entry_id = struct.pack("<BBBB", 0x00, i + 1, 0x00, 0x00)
        entry_offset = struct.pack("<I", profile_offsets[i])
        output.extend(entry_id)
        output.extend(entry_offset)

    # Index: macro entries
    for profile_idx, macro_idx, macro_offset in macro_offsets:
        entry_id = struct.pack("<BBBB", 0x01, profile_idx + 1, macro_idx, 0x00)
        entry_offset = struct.pack("<I", macro_offset)
        output.extend(entry_id)
        output.extend(entry_offset)

    # Profile data sections
    for section in profile_sections:
        output.extend(section)

    # Macro data sections
    for profile_idx in range(num_profiles):
        for macro_idx in active_macros:
            output.extend(macro_sections[macro_idx])

    # Padding: fill remaining space with 0xFF
    # The web configurator uses a base padding size of ~8192 bytes
    # We match the total size by observing: base = 605 * 8 = 4840 bytes of 0xFF
    # plus 312 bytes per active macro
    base_padding = 605 * 8
    macro_padding = 312 * len(active_macros) * num_profiles if active_macros else 0
    total_padding = base_padding + macro_padding
    output.extend(bytes([0xFF] * total_padding))

    return bytes(output)
```

**Critical note for implementer:** The padding calculation above is approximate — it's based on observing the existing repo's approach. The exact padding logic needs to be verified against the web configurator fixtures. The fixture comparison tests will catch any mismatch. If the test fails on padding alone (correct data but wrong total size), adjust the padding formula by comparing the actual vs expected file sizes and working backwards.

- [ ] **Step 5: Run tests to verify they pass**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_binary.py -v`

Expected: First two tests PASS (returns bytes, starts with CYFI). Fixture comparison tests may need iteration — if they fail, use the hex diff to identify where the encoding diverges from the web configurator output and fix. This is expected to be an iterative process.

- [ ] **Step 6: Debug and fix fixture mismatches**

If the fixture tests fail, use this debugging approach:

```python
# Add to the test temporarily to see the diff:
result = encode(resolved)
expected = (FIXTURES / "shinobi-default.tex").read_bytes()
for i in range(min(len(result), len(expected))):
    if result[i] != expected[i]:
        print(f"Byte {i} (0x{i:04x}): got 0x{result[i]:02x}, expected 0x{expected[i]:02x}")
        # Show context
        start = max(0, i - 8)
        print(f"  Got:      {result[start:i+8].hex(' ')}")
        print(f"  Expected: {expected[start:i+8].hex(' ')}")
        break
print(f"Sizes: got {len(result)}, expected {len(expected)}")
```

Iterate until `test_encode_default_shinobi_matches_fixture` and `test_encode_caps2ctrl_matches_fixture` both pass.

- [ ] **Step 7: Run ruff and mypy**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv run ruff check src/tex_config/binary.py --fix
uv run ruff format src/tex_config/binary.py
uv run mypy src/tex_config/binary.py
```

Expected: No errors.

- [ ] **Step 8: Commit**

```bash
git add src/tex_config/binary.py tests/test_binary.py tests/fixtures/
git commit -m "feat: add CYFI binary encoder with fixture tests"
```

---

## Task 7: CLI

**Files:**
- Create: `src/tex_config/cli.py`
- Create: `tests/test_cli.py`
- Create: `examples/shinobi-example.yaml`

- [ ] **Step 1: Write failing tests for CLI**

Create `tests/test_cli.py`:

```python
import json
from pathlib import Path

import yaml
from click.testing import CliRunner

from tex_config.cli import main

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_schema_command_writes_json(tmp_path: Path):
    output = tmp_path / "schema.json"
    runner = CliRunner()
    result = runner.invoke(main, ["schema", "--output", str(output)])
    assert result.exit_code == 0, result.output
    schema = json.loads(output.read_text())
    assert schema["type"] == "object"
    assert "keyboard" in schema["properties"]


def test_build_command_produces_tex_file(tmp_path: Path):
    config_path = tmp_path / "config.yaml"
    output_path = tmp_path / "KEYMAP.TEX"
    config_path.write_text(
        yaml.dump({"keyboard": "shinobi", "layout": "ansi"})
    )
    runner = CliRunner()
    result = runner.invoke(main, ["build", "--input", str(config_path), "--output", str(output_path)])
    assert result.exit_code == 0, result.output
    assert output_path.exists()
    data = output_path.read_bytes()
    assert data[:4] == b"CYFI"


def test_build_command_invalid_config(tmp_path: Path):
    config_path = tmp_path / "config.yaml"
    output_path = tmp_path / "KEYMAP.TEX"
    config_path.write_text(yaml.dump({"keyboard": "nonexistent"}))
    runner = CliRunner()
    result = runner.invoke(main, ["build", "--input", str(config_path), "--output", str(output_path)])
    assert result.exit_code != 0


def test_build_command_missing_input(tmp_path: Path):
    output_path = tmp_path / "KEYMAP.TEX"
    runner = CliRunner()
    result = runner.invoke(main, ["build", "--input", "/nonexistent.yaml", "--output", str(output_path)])
    assert result.exit_code != 0


def test_build_with_remaps(tmp_path: Path):
    config_path = tmp_path / "config.yaml"
    output_path = tmp_path / "KEYMAP.TEX"
    config_data = {
        "keyboard": "shinobi",
        "profiles": {
            1: {
                "layers": {
                    "normal": {"capslock": "left_control"},
                },
            },
        },
    }
    config_path.write_text(yaml.dump(config_data))
    runner = CliRunner()
    result = runner.invoke(main, ["build", "--input", str(config_path), "--output", str(output_path)])
    assert result.exit_code == 0, result.output
    data = output_path.read_bytes()
    assert data[:4] == b"CYFI"
    assert len(data) > 64  # Should have actual content
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_cli.py -v`

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement CLI**

Create `src/tex_config/cli.py`:

```python
"""Click CLI for tex-config: build and schema commands."""

import json
import sys
from pathlib import Path

import click
import yaml
from pydantic import ValidationError

from tex_config.binary import encode
from tex_config.keyboards import KEYBOARDS

# Ensure keyboard models are registered on import
import tex_config.keyboards.shinobi  # noqa: F401

from tex_config.models import Config
from tex_config.resolver import resolve


@click.group()
def main() -> None:
    """TEX keyboard configuration tool."""


@main.command()
@click.option("--input", "input_path", required=True, type=click.Path(exists=True), help="YAML/JSON config file")
@click.option("--output", "output_path", required=True, type=click.Path(), help="Output .TEX file path")
def build(input_path: str, output_path: str) -> None:
    """Build a .TEX binary from a config file."""
    try:
        raw = Path(input_path).read_text()
        data = yaml.safe_load(raw)
        config = Config(**data)
    except ValidationError as e:
        click.echo(f"Config validation error:\n{e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error reading config: {e}", err=True)
        sys.exit(1)

    if config.keyboard not in KEYBOARDS:
        click.echo(f"Unknown keyboard {config.keyboard!r}. Available: {', '.join(KEYBOARDS.keys())}", err=True)
        sys.exit(1)

    try:
        resolved = resolve(config)
        binary = encode(resolved)
    except (KeyError, ValueError) as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    Path(output_path).write_bytes(binary)
    click.echo(f"Written {len(binary)} bytes to {output_path}")


@main.command()
@click.option("--output", "output_path", required=True, type=click.Path(), help="Output JSON Schema file path")
def schema(output_path: str) -> None:
    """Export JSON Schema for config files."""
    schema_dict = Config.model_json_schema()
    Path(output_path).write_text(json.dumps(schema_dict, indent=2) + "\n")
    click.echo(f"Schema written to {output_path}")
```

- [ ] **Step 4: Create example config file**

Create `examples/shinobi-example.yaml`:

```yaml
# Example TEX Shinobi configuration
# Only specify keys you want to change — everything else keeps its default.

keyboard: shinobi
layout: ansi

profiles:
  1:
    layers:
      normal:
        # Swap CapsLock and Left Control
        capslock: left_control
        left_control: capslock
      fn1:
        # Number row becomes F-keys on FN1
        1: f1
        2: f2
        3: f3
        4: f4
        5: f5
        6: f6
        7: f7
        8: f8
        9: f9
        0: f10
        minus: f11
        equal: f12
        escape: grave
    fn_keys:
      fn1: [right_alt, mouse_middle]

macros:
  1:
    text: "Hello, World!"
  2:
    steps:
      - press: left_control
      - press: c
        delay_ms: 100
      - release: c
      - release: left_control
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_cli.py -v`

Expected: All tests PASS.

- [ ] **Step 6: Verify CLI works end-to-end**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv run tex-config build --input examples/shinobi-example.yaml --output /tmp/test.tex
xxd -l 32 /tmp/test.tex
uv run tex-config schema --output /tmp/schema.json
python3 -c "import json; s=json.load(open('/tmp/schema.json')); print(s['title'])"
```

Expected: Build produces a `.TEX` file starting with `CYFI`. Schema produces valid JSON with a title.

- [ ] **Step 7: Run ruff and mypy on entire project**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv run ruff check src/ tests/ --fix
uv run ruff format src/ tests/
uv run mypy src/
```

Expected: No errors.

- [ ] **Step 8: Commit**

```bash
git add src/tex_config/cli.py tests/test_cli.py examples/
git commit -m "feat: add CLI with build and schema commands"
```

---

## Task 8: Yoda2 and Shura Keyboard Models

**Files:**
- Create: `src/tex_config/keyboards/yoda2.py`
- Create: `src/tex_config/keyboards/shura.py`
- Modify: `src/tex_config/cli.py` — add imports for new models

- [ ] **Step 1: Write failing tests for Yoda2 and Shura**

Add to `tests/test_keyboards.py`:

```python
def test_yoda2_registered():
    assert "yoda2" in KEYBOARDS


def test_yoda2_supported_layouts():
    model = KEYBOARDS["yoda2"]
    assert "ansi" in model.supported_layouts


def test_yoda2_has_matrix():
    model = KEYBOARDS["yoda2"]
    assert "a" in model.matrix
    assert "capslock" in model.matrix


def test_shura_registered():
    assert "shura" in KEYBOARDS


def test_shura_supported_layouts():
    model = KEYBOARDS["shura"]
    assert "ansi" in model.supported_layouts


def test_shura_has_matrix():
    model = KEYBOARDS["shura"]
    assert "a" in model.matrix
    assert "capslock" in model.matrix
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest tests/test_keyboards.py::test_yoda2_registered tests/test_keyboards.py::test_shura_registered -v`

Expected: FAIL — models not registered yet.

- [ ] **Step 3: Implement Yoda2 keyboard model**

Create `src/tex_config/keyboards/yoda2.py`. Extract matrix positions from `tex_yoda_2_configurator/src/TexConfig/yoda2.py` — the `keyDeclarations` list has `TexConfKeyDecl(name, code, fn_byte, bindable)` where `fn_byte` is the matrix position. The code structure should mirror `shinobi.py` but with Yoda2-specific matrix positions and defaults.

Also fetch the Yoda2 web configurator's `TEX.LAYOUT` for its default FN1 layer and layout data:
```bash
curl -s 'https://program.tex.com.tw/yoda2/' | grep -o 'TEX.LAYOUT = {[^}]*' | head -1
```

The Yoda2 key declarations from the existing repo already have verified matrix positions. Use those as the primary source.

- [ ] **Step 4: Implement Shura keyboard model**

Create `src/tex_config/keyboards/shura.py`. Same approach as Yoda2 — extract from `tex_yoda_2_configurator/src/TexConfig/shura.py` and cross-reference with the Shura web configurator.

- [ ] **Step 5: Register new models in CLI imports**

Modify `src/tex_config/cli.py` — add after the shinobi import:

```python
import tex_config.keyboards.yoda2  # noqa: F401
import tex_config.keyboards.shura  # noqa: F401
```

- [ ] **Step 6: Run all tests**

Run: `cd /home/james.ferguson/src/shinobi && uv run pytest -v`

Expected: All tests PASS.

- [ ] **Step 7: Commit**

```bash
git add src/tex_config/keyboards/yoda2.py src/tex_config/keyboards/shura.py src/tex_config/cli.py tests/test_keyboards.py
git commit -m "feat: add Yoda2 and Shura keyboard models"
```

---

## Task 9: Pre-commit Setup and Final Polish

**Files:**
- Modify: `.pre-commit-config.yaml` (already exists)
- Create: `tests/conftest.py`

- [ ] **Step 1: Create shared test fixtures**

Create `tests/conftest.py`:

```python
"""Shared test fixtures."""

from pathlib import Path

import pytest


@pytest.fixture
def fixtures_dir() -> Path:
    return Path(__file__).parent / "fixtures"
```

- [ ] **Step 2: Install pre-commit hooks**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv run pre-commit install
```

Expected: `pre-commit installed at .git/hooks/pre-commit`

- [ ] **Step 3: Run full test suite with coverage**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv pip install pytest-cov
uv run pytest --cov=tex_config --cov-report=term-missing -v
```

Expected: All tests PASS. Coverage report shows which lines are untested.

- [ ] **Step 4: Run all linters**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv run ruff check src/ tests/ --fix
uv run ruff format src/ tests/
uv run mypy src/
```

Expected: No errors.

- [ ] **Step 5: Run pre-commit on all files**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv run pre-commit run --all-files
```

Expected: All hooks pass.

- [ ] **Step 6: Final end-to-end verification**

Run:
```bash
cd /home/james.ferguson/src/shinobi
uv run tex-config schema --output /tmp/tex-config-schema.json
echo "Schema exported successfully"
uv run tex-config build --input examples/shinobi-example.yaml --output /tmp/KEYMAP.TEX
echo "Build completed successfully"
xxd -l 64 /tmp/KEYMAP.TEX
```

Expected: Both commands succeed. Binary starts with `CYFI`.

- [ ] **Step 7: Commit**

```bash
git add tests/conftest.py
git commit -m "chore: add test fixtures and verify full pipeline"
```
