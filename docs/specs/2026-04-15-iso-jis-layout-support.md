# ISO and JIS Layout Support

## Goal

Add ISO and JIS layout support for all four keyboards (Shinobi, Yoda2, Kodachi, Shura), enabling `layout: iso` and `layout: jis` in user config files.

## Architecture

The matrix for each keyboard becomes a superset of all layouts — ISO/JIS-only positions are added alongside existing ANSI positions. Each layout gets its own `LayoutDefaults` that declares non-identity default key assignments (`key_assignments`) for positions whose firmware default keycode differs from the ANSI identity keycode. The resolver consults `key_assignments` when computing the source keycode for remap records.

FN positions and FN1 layer defaults are layout-independent (same across ANSI/ISO/JIS, confirmed from TEX configurator GENERATE data).

## New Keycodes

Add to `keycode.py`. These are standard USB HID codes used by ISO and JIS keyboards:

| Name | Value | TEX name | Description |
|------|-------|----------|-------------|
| `non_us_hash` | 50 | CODE42 | ISO `#~` key (next to Enter on some ISO boards) |
| `non_us_backslash` | 100 | CODE45 | ISO `<>` key next to left shift |
| `international1` | 135 | CODE56 | JIS `_` / Ro key on shift row |
| `international2` | 136 | CODE133 | JIS Katakana/Hiragana key |
| `international3` | 137 | CODE14 | JIS `¥` / Pipe key on number row |
| `international4` | 138 | CODE132 | JIS Henkan (変換) key |
| `international5` | 139 | CODE131 | JIS Muhenkan (無変換) key |

## Matrix Additions

Each keyboard's matrix becomes a superset. New positions are added with names describing their physical function. Key names must exist in KEYCODES so users can reference them in configs.

### Shinobi

Add 5 positions (currently 95 ANSI keys → 100 total):

| Name | Hex | colRow | Used by | Default keycode |
|------|-----|--------|---------|-----------------|
| `non_us_backslash` | 0x1A | 3,2 | ISO, JIS | `non_us_backslash` (100) |
| `international1` | 0x39 | 7,1 | JIS | `international1` (135) |
| `international3` | 0x2E | 5,6 | JIS | `international3` (137) |
| `international5` | 0x6F | 13,7 | JIS | `international5` (139) |
| `international2` | 0x6E | 13,6 | JIS | `international2` (136) |

Note: Position 0x2E (5,6) does not exist in the current Shinobi matrix. It's the split-backspace/JIS-yen PCB position. The Yoda2 already has this as `split_backspace`.

### Yoda2

Add 4 positions (currently 95 ANSI keys → 99 total). Rename `split_backspace` → `international3`:

| Name | Hex | colRow | Used by | Notes |
|------|-----|--------|---------|-------|
| `non_us_backslash` | 0x1A | 3,2 | ISO, JIS | new |
| `international1` | 0x39 | 7,1 | JIS | new |
| `international5` | 0x6F | 13,7 | JIS | new |
| `international2` | 0x6E | 13,6 | JIS | new |
| `international3` | 0x2E | 5,6 | JIS | rename from `split_backspace` |

### Kodachi

Inherits Yoda2 matrix. No additional changes.

### Shura

Add 5 positions (currently 69 ANSI keys → 74 total):

| Name | Hex | colRow | Used by | Notes |
|------|-----|--------|---------|-------|
| `non_us_backslash` | 0x1A | 3,2 | ISO, JIS | new |
| `international1` | 0x39 | 7,1 | JIS | new |
| `international3` | 0x2E | 5,6 | JIS | new (number row yen key) |
| `international5` | 0x18 | 3,0 | JIS | new (bottom row muhenkan — different position from Shinobi's 13,7!) |
| `international2` | 0x28 | 5,0 | JIS | new (bottom row katakana — different position from Shinobi's 13,6!) |

Note: The Shura puts muhenkan/katakana in the bottom-row gap positions (3,0 and 5,0) that are unused in ANSI, rather than at column 13 like Shinobi/Yoda2.

## Layout Defaults — `key_assignments`

`key_assignments` declares which positions have non-identity default keycodes in a given layout. Format: `{(position_name, layer_name): target_keycode_name}`.

The resolver uses this to determine the correct source keycode when building remap records. For ANSI, `key_assignments` is empty (all identity). For ISO/JIS, it maps positions to their firmware-default keycodes.

### Shinobi / Yoda2 / Kodachi — ISO

```python
key_assignments={
    ("fn_key", "normal"): "right_alt",       # position 6,0 sends R_ALT in ISO
    ("backslash", "normal"): "enter",         # position 4,4 sends ENTER (ISO enter top)
    ("enter", "normal"): "backslash",         # position 1,2 sends BACKSLASH (moved)
}
```

### Shinobi / Yoda2 / Kodachi — JIS

```python
key_assignments={
    ("fn_key", "normal"): "right_alt",              # position 6,0 sends R_ALT
    ("backslash", "normal"): "enter",                # position 4,4 sends ENTER (JIS enter)
    ("enter", "normal"): "backslash",                # position 1,2 sends BACKSLASH
}
```

Note: `international3` at 0x2E is identity in JIS (sends `international3` keycode). Similarly, `international5`, `international2`, `international1`, and `non_us_backslash` are all identity — their matrix name matches their keycode name.

### Shura — ISO

```python
key_assignments={
    ("backslash", "normal"): "enter",         # position 4,4 sends ENTER (ISO enter)
    ("enter", "normal"): "backslash",         # position 1,2 sends BACKSLASH
}
```

Note: No `fn_key` change — the Shura uses capslock (5,4) as FN, which doesn't change between layouts.

### Shura — JIS

```python
key_assignments={
    ("escape", "normal"): "grave",                   # position 0,7 sends grave in JIS, not ESC
    ("backslash", "normal"): "enter",                 # position 4,4 sends ENTER
    ("enter", "normal"): "backslash",                 # position 1,2 sends BACKSLASH
}
```

### FN positions and FN1 defaults

Same across all three layouts for each keyboard (confirmed from configurator GENERATE data). Reuse the existing ANSI `fn_positions` and `fn1_defaults`.

## Resolver Change

In `resolver.py`, when computing the source keycode for a key remap, check `key_assignments` first:

```python
# Before (ANSI-only):
src = name_to_code(source_name)

# After (layout-aware):
default_name = defaults.key_assignments.get((source_name, layer_name), source_name)
src = name_to_code(default_name)
```

This means: if ISO declares `("fn_key", "normal"): "right_alt"`, then remapping `fn_key` in ISO uses R_ALT (230) as the source keycode instead of G12 (203). For ANSI, `key_assignments` is empty, so behavior is unchanged.

The same lookup applies when processing fn_keys overrides in the resolver.

## `supported_layouts` Update

All 4 keyboards change from `["ansi"]` to `["ansi", "iso", "jis"]`.

## Files Changed

| File | Change |
|------|--------|
| `src/tex_config/keycode.py` | Add 7 international keycodes |
| `src/tex_config/keyboards/shinobi.py` | Add 5 matrix positions, ISO/JIS LayoutDefaults, update supported_layouts |
| `src/tex_config/keyboards/yoda2.py` | Add 4 matrix positions, rename split_backspace→international3, ISO/JIS LayoutDefaults, update supported_layouts |
| `src/tex_config/keyboards/kodachi.py` | ISO/JIS LayoutDefaults (matrix inherited from yoda2), update supported_layouts |
| `src/tex_config/keyboards/shura.py` | Add 5 matrix positions, ISO/JIS LayoutDefaults, update supported_layouts |
| `src/tex_config/resolver.py` | Layout-aware source keycode lookup via key_assignments |
| `tests/test_keycode.py` | Tests for new keycodes |
| `tests/test_keyboards.py` | Tests for new matrix positions, layout defaults, supported_layouts |
| `tests/test_resolver.py` | Tests for layout-aware source keycode resolution |

## Out of Scope

- Layout-specific `available_keys` validation (ANSI users can currently reference ISO/JIS-only key names without error — harmless but imprecise)
- Binary fixture tests for ISO/JIS (no captured .TEX files from ISO/JIS configurators)
- ISO/JIS character-to-key mapping for macro text expansion (currently US ANSI only)
