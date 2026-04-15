# tex-config

A local, offline CLI tool for configuring [TEX](https://tex.com.tw/) mechanical keyboards. Reads a declarative YAML config and produces a `.TEX` binary firmware file — no web browser required.

> **This project is not affiliated with TEX Electronics.**

## Supported Keyboards

- **Shinobi** (ANSI, ISO, JIS)
- **Yoda2** (ANSI)
- **Shura** (ANSI)

## Why

TEX keyboards are configured through a [web tool](https://program.tex.com.tw/shinobi/) that produces a `.TEX` binary file you copy to the keyboard's USB storage. This works, but:

- Requires an internet connection and a running server
- No way to version-control your config
- No way to diff changes
- Re-creating a config from scratch if you want to tweak one key

`tex-config` replaces the web tool with a simple YAML file and a CLI command.

## Install

Requires Python 3.12+.

```bash
pip install .
```

Or with [uv](https://docs.astral.sh/uv/):

```bash
uv pip install .
```

## Quick Start

1. Create a config file (e.g., `my-keyboard.yaml`):

```yaml
keyboard: shinobi
layout: ansi

profiles:
  1:
    layers:
      normal:
        capslock: left_control
        left_control: capslock
      fn1:
        "1": f1
        "2": f2
        "3": f3
        escape: grave
    fn_keys:
      fn1: [right_alt, mouse_middle]
```

2. Build the `.TEX` file:

```bash
tex-config build --input my-keyboard.yaml --output KEYMAP.TEX
```

3. Copy `KEYMAP.TEX` to the keyboard:
   - Flip DIP switch 6 to ON
   - Reconnect the keyboard (it mounts as a USB drive)
   - Copy the file to the drive
   - Disconnect, flip DIP 6 OFF and DIP 1/2/3 ON for the profile you want
   - Reconnect

## Config Format

Only specify what you want to change. Everything else keeps the keyboard's default.

### Key Remapping

Remap keys on any layer:

```yaml
profiles:
  1:
    layers:
      normal:
        capslock: left_control      # CapsLock becomes Ctrl
        right_alt: fn1              # Right Alt activates FN1 layer
      fn1:
        "1": f1                     # FN1+1 = F1
        escape: grave               # FN1+Esc = backtick
      fn2:
        h: left_arrow               # Vim-style arrows on FN2
        j: down_arrow
        k: up_arrow
        l: right_arrow
```

Layers: `normal`, `fn1`, `fn2`, `fn3`

### FN Key Assignment

Choose which physical keys activate each FN layer (max 4 per layer):

```yaml
profiles:
  1:
    fn_keys:
      fn1: [right_alt, mouse_middle]
      fn2: [capslock]
```

### Macros

Define macros and bind them to keys:

```yaml
profiles:
  1:
    layers:
      fn1:
        f1: macro_1               # FN1+F1 triggers macro 1
        f2: macro_2

macros:
  1:
    text: "Hello, World!"          # Type a string (US ANSI layout)
  2:
    text: "git commit -m \"\""
    delay_ms: 30                   # Override inter-key delay (default 50ms)
  3:
    steps:                         # Explicit key sequences
      - press: left_control
      - press: c
        delay_ms: 100
      - release: c
      - release: left_control
```

The `text` shorthand handles uppercase (shift-wrapping) and shifted symbols automatically.

### Multiple Profiles

The keyboard supports 3 profiles, selectable via DIP switches:

```yaml
profiles:
  1:
    layers:
      normal:
        capslock: left_control
  2:
    layers:
      normal:
        capslock: escape           # Profile 2: Caps = Esc instead
  # Profile 3: unmodified defaults
```

## CLI Reference

### `tex-config build`

```
tex-config build --input config.yaml --output KEYMAP.TEX
```

Validates the config, resolves it against the keyboard's defaults, and writes the firmware binary. Exits non-zero with a clear error on invalid input.

### `tex-config schema`

```
tex-config schema --output schema.json
```

Exports a JSON Schema for the config format. Use it in your editor for autocomplete and validation — most editors support JSON Schema for YAML files.

## Key Names

All key names are lowercase with underscores. Some common ones:

| Key | Name |
|-----|------|
| A-Z | `a` through `z` |
| 0-9 | `"0"` through `"9"` (quote in YAML) |
| F1-F12 | `f1` through `f12` |
| Modifiers | `left_control`, `right_shift`, `left_alt`, `left_win`, etc. |
| Navigation | `home`, `end`, `page_up`, `page_down`, `insert`, `delete` |
| Arrows | `up_arrow`, `down_arrow`, `left_arrow`, `right_arrow` |
| Symbols | `minus`, `equal`, `left_bracket`, `right_bracket`, `backslash`, `semicolon`, `apostrophe`, `grave`, `comma`, `period`, `slash` |
| Special | `escape`, `enter`, `tab`, `spacebar`, `backspace`, `capslock` |
| FN layers | `fn1`, `fn2`, `fn3` |
| Media | `play_pause`, `stop`, `prev_track`, `next_track`, `mute`, `vol_up`, `vol_down` |
| Mouse | `mouse_left`, `mouse_middle`, `mouse_right` |
| Macros | `macro_1` through `macro_12` (as remap targets only) |
| Disable | `disable` (unbinds a key) |

Run `tex-config schema --output schema.json` for the complete list.

## Development

```bash
uv venv && uv pip install -e . && uv pip install pytest ruff mypy pre-commit
uv run pytest                    # Run tests (178 tests)
uv run ruff check src/ tests/   # Lint
uv run mypy src/                 # Type check
uv run pre-commit install        # Install git hooks
```

## How It Works

The tool reverse-engineers the `.TEX` binary format (CYFI) used by TEX keyboard firmware. It produces delta-only binaries — only changed keys are written, matching the output of the official web configurator byte-for-byte (verified against captured fixtures).

Binary format details are documented in [`docs/specs/2026-04-15-tex-config-design.md`](docs/specs/2026-04-15-tex-config-design.md).

## License

[GPLv3](LICENSE)
