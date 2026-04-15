# TEX Keyboard Configurator — Design Spec

## Overview

A Python CLI tool that reads a declarative YAML/JSON configuration file and produces a `.TEX` binary firmware configuration file for TEX keyboards (Shinobi, Yoda2, Shura). The tool validates configs against a JSON Schema exported from its own Pydantic models.

## Goals

1. Replace the web configurator at `program.tex.com.tw/shinobi/` with a local, offline tool
2. Support all TEX keyboard models that use the CYFI binary format (Shinobi, Yoda2, Shura)
3. Human-readable, declarative config files — users specify only what they want to change
4. Strong validation with clear error messages before any binary is generated
5. Byte-compatible output with the official web configurator for the same logical config

## Non-Goals (for initial release)

- GUI
- Reading/dumping existing `.TEX` files back to YAML (future `dump` command)
- Config diffing (future `diff` command)
- Live keyboard communication / flashing

## Project Tooling

- **Python 3.12+** — minimum version
- **pyproject.toml** — single project definition file (PEP 621), no setup.py/setup.cfg
- **uv** — dependency management and virtualenv
- **ruff** — linting and formatting (replaces black, isort, flake8)
- **mypy** — strict type checking
- **pytest** — test framework with coverage reporting
- **pre-commit** — hooks for ruff, mypy on commit
- **Click** — CLI framework
- **Pydantic v2** — config models, validation, JSON Schema export
- **PyYAML** — YAML parsing

The project is installable as a CLI tool via `pip install .` which exposes the `tex-config` command.

## CLI Interface

### `tex-config build`

```
tex-config build --input config.yaml --output KEYMAP.TEX
```

Reads a YAML (or JSON) config file, validates it, resolves it against keyboard defaults, and writes the `.TEX` binary. Exits non-zero with a clear error message on validation failure.

### `tex-config schema`

```
tex-config schema --output schema.json
```

Exports the JSON Schema derived from the Pydantic config models. Users can reference this schema in their editor for autocomplete and inline validation.

## Config File Format

### Example

```yaml
keyboard: shinobi
layout: ansi

profiles:
  1:
    layers:
      normal:
        capslock: left_control
      fn1:
        1: f1
        2: f2
        esc: grave
    fn_keys:
      fn1: [right_alt, middle_mouse]

  2:
    layers:
      fn2:
        k: up
        j: down
        h: left
        l: right
    fn_keys:
      fn2: [capslock]

macros:
  1:
    text: "Hello"

  2:
    text: "git commit -m \"\""
    delay_ms: 30

  3:
    steps:
      - press: left_control
      - press: c
        delay_ms: 100
      - release: c
      - release: left_control
```

### Semantics

- **`keyboard`** (required): one of `shinobi`, `yoda2`, `shura`
- **`layout`** (default `ansi`): one of `ansi`, `iso`, `jis` — must be supported by the keyboard
- **`profiles`** (optional): dict keyed by profile number (1-3). Omitted profiles get unmodified defaults.
- **`profiles.N.layers`** (optional): dict keyed by layer name (`normal`, `fn1`, `fn2`, `fn3`). Each layer is a dict of `source_key: target_key` overrides. Only changed keys need to be listed.
- **`profiles.N.fn_keys`** (optional): dict keyed by FN layer name (`fn1`, `fn2`, `fn3`). Each value is a list of key names (max 4) that activate that FN layer when held. Specifying fn_keys for a layer replaces the defaults for that layer entirely.
- **`macros`** (optional): dict keyed by macro number (1-12). Each macro has either `text` (shorthand) or `steps` (explicit), not both.

### Macro `text` Expansion

The `text` shorthand expands characters to press/release sequences assuming a US ANSI keyboard layout:

- Lowercase letter `a` → `press a`, `release a`
- Uppercase letter `A` → `press left_shift`, `press a`, `release a`, `release left_shift`
- Digits and unshifted symbols (`1234567890-=[];'\,./ `) → press/release the corresponding key
- Shifted symbols (`!@#$%^&*()_+{}|:"<>?~`) → shift-wrapped press/release
- Space → `press spacebar`, `release spacebar`
- `\n` → `press enter`, `release enter`
- `\t` → `press tab`, `release tab`

Characters that cannot be mapped to a USB HID keycode (e.g., unicode, accented characters) cause a validation error listing the unsupported characters and their positions in the string.

Default inter-key delay is 50ms, overridable via `delay_ms` on the macro.

### Validation Rules

- `keyboard` must be a registered model
- `layout` must be supported by the chosen keyboard
- Profile numbers must be 1, 2, or 3
- Macro numbers must be 1-12
- All key names (in layers, fn_keys, macro steps) must exist in the keycode registry
- Layer names must be `normal`, `fn1`, `fn2`, `fn3`
- FN key lists: max 4 entries per layer
- Macro steps: each step must have exactly one of `press` or `release`
- Macro `text` and `steps` are mutually exclusive

## Architecture

### Project Structure

```
tex-config/
├── src/tex_config/
│   ├── __init__.py
│   ├── cli.py                # Click CLI: build, schema commands
│   ├── models.py             # Pydantic models for config file schema
│   ├── keycode.py            # USB HID keycode ↔ human name registry
│   ├── keyboards/
│   │   ├── __init__.py       # KeyboardModel protocol + KEYBOARDS registry
│   │   ├── shinobi.py        # Shinobi matrix, defaults, available keys
│   │   ├── yoda2.py          # Yoda2 matrix, defaults, available keys
│   │   └── shura.py          # Shura matrix, defaults, available keys
│   ├── resolver.py           # Merge user config + keyboard defaults → IR
│   └── binary.py             # CYFI binary encoder
├── tests/
│   ├── conftest.py
│   ├── test_models.py        # Config parsing and validation
│   ├── test_keycode.py       # Keycode registry
│   ├── test_resolver.py      # Config resolution logic
│   ├── test_binary.py        # Binary encoding, round-trip tests
│   ├── test_cli.py           # CLI integration tests
│   └── fixtures/             # Known-good .TEX files from web configurator
│       ├── shinobi-default.tex
│       ├── shinobi-caps2ctrl.tex
│       └── ...
├── examples/
│   └── shinobi-example.yaml
└── pyproject.toml
```

### Data Flow

```
YAML file
  → Parse + Pydantic validation (models.py)
  → Resolve: merge overrides with keyboard defaults (resolver.py)
  → Intermediate representation (ResolvedConfig)
  → Binary encode (binary.py)
  → .TEX file
```

### Module Responsibilities

**`keycode.py`** — Single source of truth for USB HID keycodes. Maps human names (e.g., `capslock`) to numeric codes (0x39) and back. Shared across all keyboard models. Also defines the character-to-keycode mapping used by macro `text` expansion (including shift requirements).

**`keyboards/*.py`** — Each keyboard model defines:
- `name`: model identifier string
- `supported_layouts`: which of ANSI/ISO/JIS are available
- `matrix`: mapping from key name to hardware matrix position byte (`col * 8 + row`)
- `defaults`: per-layout default key assignments and default FN layer bindings, sourced from the web configurator's `TEX.LAYOUT` data
- `available_keys`: which keys physically exist on this model

Models are registered in a `KEYBOARDS` dict in `keyboards/__init__.py`.

**`models.py`** — Pydantic v2 `BaseModel` subclasses defining the config file schema:
- `Config`, `ProfileConfig`, `MacroConfig`, `MacroStep`
- Custom validators for all the rules listed above
- Key name validation delegates to the keycode registry
- `Config.model_json_schema()` produces the JSON Schema for the `schema` command

**`resolver.py`** — Takes a validated `Config` and a `KeyboardModel`, produces a `ResolvedConfig`:
- For each profile, computes the delta: which keys differ from the keyboard's defaults
- Resolves FN key position assignments to matrix position bytes
- Expands macro `text` shorthand into explicit press/release step sequences
- `ResolvedConfig` contains only numeric keycodes, layer indices, matrix positions — no human names

**`binary.py`** — Takes a `ResolvedConfig`, produces `bytes`:
- Two-pass encoding: first pass computes section sizes and index offsets, second pass writes bytes
- Profile sections: `0x0220` key mapping records, `0x0294`-`0x0297` FN position records, zero terminator
- Macro sections: 640-byte fixed slots with 4-byte records (keycode, operation, delay LE16)
- Pads with `0xFF` to complete the file

**`cli.py`** — Click commands:
- `build`: load YAML → validate → resolve → encode → write file
- `schema`: export JSON Schema → write file

## Binary Format Reference

### File Structure

| Section | Description |
|---------|-------------|
| Header | 4 bytes `CYFI` + 2 bytes reserved (0x0000) + 2 bytes entry count (LE16) |
| Index table | N entries × 8 bytes: 4-byte entry ID + 4-byte data offset (LE32) |
| Profile data | Variable-length 8-byte records per profile, zero-terminated |
| Macro data | 640-byte fixed slots per macro |
| Padding | `0xFF` fill |

### Index Entry IDs

- `00 PP 00 00` — profile PP (01-03)
- `01 PP MM 00` — macro MM (00-11) for profile PP (01-03)

### Key Mapping Record (8 bytes)

```
02 20 KK LL VV VV 00 00
      ^^       key (USB HID code)
         ^^    layer (00=normal, 01=FN1, 02=FN2, 03=FN3)
               ^^ ^^ target keycode (LE16)
```

### FN Position Record (8 bytes)

```
02 9X CC 00 P1 P2 P3 P4
      ^^ FN layer (4=FN1, 5=FN2, 6=FN3, 7=trackpoint)
         ^^ count of active positions
               ^^^^^^^^^^^^^^^^ position bytes (col*8+row), unused slots = 0xFF
```

### Macro Record (4 bytes per event)

```
KK OO DD DD
^^ keycode
   ^^ operation (0x3c=press, 0x5c=release, 0xfc=end)
      ^^^^^ delay in ms (LE16)
```

Macro records within a slot are joined by `0x80 0x00` separator bytes. Each slot terminates with `00 fc c8 00` and is padded with `0xFF` to 640 bytes total.

## Testing Strategy

### Unit Tests

- **`test_keycode.py`**: all key names resolve to correct HID codes and back; no duplicate names; no duplicate codes
- **`test_models.py`**: valid configs parse; invalid configs produce clear errors (bad key names, out-of-range profiles, mutually exclusive macro fields, etc.)
- **`test_resolver.py`**: overrides correctly applied; defaults preserved for unspecified keys; macro text expansion produces correct sequences (including shift for uppercase); FN positions resolved to correct matrix bytes

### Integration Tests

- **`test_binary.py`**: encode known configs and compare byte-for-byte against `.TEX` fixtures captured from the web configurator. Test cases:
  - Default config (no overrides) per keyboard model
  - Single key remap (e.g., CapsLock → Ctrl)
  - Multiple remaps across profiles
  - FN layer key assignments (FN1, FN2, FN3)
  - Macro with explicit steps
  - Macro with text shorthand
  - Combined: remaps + FN layers + macros

### CLI Tests

- **`test_cli.py`**: invoke `build` and `schema` via Click's test runner; verify exit codes, output file existence, and error messages for invalid input

## Data Sources

The key declaration data and default layouts are derived from two sources:

1. **Web configurator JavaScript** (`tex.js`): contains `TEX.KEYCODE` (USB HID code mapping) and `TEX.LAYOUT` (per-keyboard, per-layout default key assignments with matrix positions)
2. **Existing open-source repo** (`garzoc/tex_yoda_2_configurator`): provides cross-referenced key declarations with verified matrix position bytes for Shinobi, Yoda2, and Shura

Both sources will be cross-referenced during implementation to ensure accuracy.

## Future Extensibility

The architecture supports these additions without rework:

- **`validate` command**: stop after the resolve step, report any issues
- **`dump` command**: parse a `.TEX` binary → `ResolvedConfig` → YAML output (reverse of `build`)
- **`diff` command**: compare two `ResolvedConfig`s (from files or configs)
- **New keyboard models**: add a new file in `keyboards/`, register it
- **Settings support**: trackpoint sensitivity, LED timing, key debounce etc. — extend `Config` model and binary encoder
