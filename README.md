# tex-config

A local, offline CLI tool for configuring [TEX](https://tex.com.tw/) mechanical keyboards. Reads a declarative YAML config and produces a `.TEX` binary firmware file — no web browser required.

> **This project is not affiliated with TEX Electronics.**

## Supported Keyboards

- **Kodachi** (ANSI, ISO, JIS) — [configurator](https://program.tex.com.tw/kodachi/)
- **Shinobi** (ANSI, ISO, JIS) — [configurator](https://program.tex.com.tw/shinobi/)
- **Yoda2** (ANSI, ISO, JIS) — [configurator](https://program.tex.com.tw/yoda2/)
- **Shura** (ANSI, ISO, JIS) — [configurator](https://program.tex.com.tw/shura/)

## Why

TEX keyboards are configured through a [web tool](https://program.tex.com.tw/shinobi/) that produces a `.TEX` binary file you copy to the keyboard's USB storage. This works, but:

- It requires an internet connection and a running server
- It provides no way to version-control your config
- It provides no way to diff changes
- It forces you to re-create your entire config from scratch to tweak one key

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

1. Export the schema for editor support (This step is optional but recommended; see [Schema](#tex-config-schema) below):

```bash
tex-config schema --output tex-config-schema.json
```

2. Create a config file (e.g., `my-keyboard.yaml`):

```yaml
# yaml-language-server: $schema=tex-config-schema.json
keyboard: shinobi
layout: ansi

profiles:
  profile_1:
    layers:
      normal:
        capslock: left_control
        left_control: capslock
      fn1: 
        # with fn1 (that's also middle mouse) to do vi-style motion
        h: left_arrow
        j: down_arrow
        k: up_arrow
        l: right_arrow
```

3. Build the `.TEX` file:

```bash
tex-config build --input my-keyboard.yaml --output KEYMAP.TEX
```

4. Copy `KEYMAP.TEX` to the keyboard:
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
  profile_1:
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

Choose which physical keys activate each FN layer (up to 4 per layer, limited by the binary format):

```yaml
profiles:
  profile_1:
    fn_keys:
      fn1: [right_alt, mouse_middle]
      fn2: [capslock]
```

If you don't specify FN key positions, the keyboard's hardware defaults are used (see [Firmware Defaults](#firmware-defaults) below).

### Macros

Define macros and bind them to keys:

```yaml
profiles:
  profile_1:
    layers:
      fn1:
        f1: macro_1               # FN1+F1 triggers macro 1
        f2: macro_2

macros:
  macro_1:
    text: "Hello, World!"          # Type a string (US ANSI layout)
  macro_2:
    text: "git commit -m \"\""
    delay_ms: 30                   # Override inter-key delay (default 50ms)
  macro_3:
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
  profile_1:
    layers:
      normal:
        capslock: left_control
  profile_2:
    layers:
      normal:
        capslock: escape           # Profile 2: Caps = Esc instead
  # profile_3: unmodified defaults
```

## Firmware Defaults

Loading a `.TEX` profile file **overrides the keyboard's built-in defaults**. Your config starts from a clean slate: every key sends its standard keycode unless you explicitly remap it. The firmware's factory-mode key swaps and per-profile variations do not carry over.

This means that if the keyboard's factory defaults include swaps or remaps you rely on, you need to replicate them in your config.

### Shinobi example

The Shinobi's firmware defaults (documented in the [user manual](https://cdn.shopify.com/s/files/1/0052/5814/9978/files/Shinobi_A5.pdf?v=1592894303)) vary by DIP switch. Without a `.TEX` file loaded:

| DIP Port | Effect |
|----------|--------|
| Port 1 | Swap Fn and Left Ctrl |
| Port 2 | Swap Left Alt/Win, remap Right Alt to Right Win, remap App to Right Alt |
| Port 3 | Port 1 + Port 2 combined |
| Port 4 | Enable Mouse_Fn dual function (Fn+TrackPoint = scroll, Fn click = middle mouse) |
| Port 5 | Reverse TrackPoint scroll direction |
| Port 6 | File system mode (for loading `.TEX` files) |

With a `.TEX` file loaded, Ports 1-3 select profiles instead, and the swaps above no longer apply. To replicate the Port 1 Fn/Ctrl swap in your config:

```yaml
profiles:
  profile_1:
    layers:
      normal:
        fn_key: left_control
    fn_keys:
      fn1: [left_control, mouse_middle]
```

To replicate the Port 2 Alt/Win swap:

```yaml
profiles:
  profile_1:
    layers:
      normal:
        left_alt: left_win
        left_win: left_alt
        right_alt: right_win
        application: right_alt
```

Other TEX keyboards likely have similar per-profile firmware defaults. Check your keyboard's user manual for details.

### FN layer defaults

The FN layer has built-in defaults that apply regardless of whether a `.TEX` file is loaded (Shinobi):

| Combo | Action |
|-------|--------|
| FN + Arrow Up | Stop |
| FN + Arrow Left | Previous Track |
| FN + Arrow Down | Play/Pause |
| FN + Arrow Right | Next Track |
| FN + 1-9 | TrackPoint sensitivity (9 steps) |

You can override these by remapping keys on the `fn1` layer in your config.

## CLI Reference

### `tex-config build`

```
tex-config build --input config.yaml --output KEYMAP.TEX
```

Validates the config, resolves it against the keyboard's defaults, and writes the firmware binary. Exits non-zero with a clear error on invalid input.

### `tex-config schema`

```
tex-config schema --output tex-config-schema.json
```

Exports a JSON Schema for the config format. Use it in your editor for autocomplete and inline validation.

To enable schema support, add a modeline comment as the first line of your YAML config:

```yaml
# yaml-language-server: $schema=tex-config-schema.json
keyboard: shinobi
...
```

This is recognised by the [YAML Language Server](https://github.com/redhat-developer/yaml-language-server) in LSP-compatible editors (for VS Code install the [YAML extension](https://marketplace.visualstudio.com/items?itemName=redhat.vscode-yaml)). It provides autocompletion for key names, validation of profile/macro numbers, and inline error highlighting.

The path in the modeline is relative to the YAML file. You can also use an absolute path or a URL.

## Key Names

All key names are lowercase with underscores. Some common ones:

| Key | Name |
|-----|------|
| A-Z | `a` through `z` |
| 0-9 | `0` through `9` |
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
uv run pytest                    # Run tests
uv run ruff check src/ tests/   # Lint
uv run mypy src/                 # Type check
uv run pre-commit install        # Install git hooks
```

## How It Works

The tool reverse-engineers the `.TEX` binary format (CYFI) used by TEX keyboard firmware. It produces delta-only binaries — only remapped keys are written. The keyboard firmware fills in defaults for any key not explicitly listed. (The official web configurator writes full-state binaries that include identity mappings for every key, but the firmware accepts either format.)

Binary format details are documented in [`docs/specs/2026-04-15-tex-config-design.md`](docs/specs/2026-04-15-tex-config-design.md).

## Acknowledgements

Matrix positions, key codes, and default layer bindings are verified against the official TEX web configurators (`program.tex.com.tw/{kodachi,shinobi,yoda2,shura}/build/tex.js`).

[garzoc/tex_yoda_2_configurator](https://github.com/garzoc/tex_yoda_2_configurator) independently reverse-engineered the same binary format and provided valuable cross-references for verifying matrix positions and key declarations.

| | tex_yoda_2_configurator | tex-config |
|---|---|---|
| Config format | Python API calls | Declarative YAML |
| Binary encoding | Delta-only (changed keys) | Delta-only (changed keys) |
| Macro support | Partial | Full (including text shorthand) |
| Validation | None | Pydantic with JSON Schema export |
| Keyboards | Shinobi, Yoda2, Shura | Kodachi, Shinobi, Yoda2, Shura |

## License

[GPLv3](LICENSE)
