"""CYFI binary encoder: produces .TEX firmware files."""

from __future__ import annotations

import struct
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tex_config.resolver import ResolvedConfig, ResolvedProfile

MAGIC = b"CYFI"
RECORD_SIZE = 8
MACRO_SLOT_SIZE = 640

# FN layer name → layer code byte
FN_LAYER_CODES: dict[str, int] = {
    "fn1": 0x94,
    "fn2": 0x95,
    "fn3": 0x96,
    "fntp": 0x97,
}


def _encode_profile(profile: ResolvedProfile) -> bytearray:
    """Encode a single profile's data section (preamble + keys + fn + terminator)."""
    data = bytearray()

    # Preamble
    data.extend(b"\x02\x20\x00\x00\x00\x00\x00\x00")

    # Macro binding records (0x0218): sorted by (macro_index, layer, keycode)

    for mb in sorted(
        profile.macro_bindings,
        key=lambda b: (b.macro_index, b.layer_index, b.source_keycode),
    ):
        # Format: 02 18 MI 00 KK LL 01 00
        # MI = macro index (0-based), KK = keycode, LL = 0x3C + layer_index
        data.extend(
            struct.pack(
                "BBBB BBBB",
                0x02,
                0x18,
                mb.macro_index,
                0x00,
                mb.source_keycode,
                0x3C + mb.layer_index,
                0x01,
                0x00,
            ),
        )
        # For FN layer bindings, also emit a disable record on that layer
        if mb.layer_index > 0:
            data.extend(
                struct.pack(
                    "<BBBB HBB",
                    0x02,
                    0x20,
                    mb.source_keycode,
                    mb.layer_index,
                    0xFF,
                    0x00,
                    0x00,
                ),
            )

    # Key mapping records, sorted by (source_keycode, layer)
    for (src, layer), target in sorted(profile.key_changes.items()):
        data.extend(
            struct.pack("<BBBB HBB", 0x02, 0x20, src, layer, target, 0x00, 0x00),
        )

    # FN position records, sorted alphabetically by fn name
    for fn_name in sorted(profile.fn_positions):
        positions = profile.fn_positions[fn_name]
        layer_code = FN_LAYER_CODES[fn_name]
        count = len(positions)
        # Pad positions to 4 bytes with 0xFF
        pos_bytes = list(positions) + [0xFF] * (4 - len(positions))
        data.extend(
            struct.pack(
                "BBBB BBBB",
                0x02,
                layer_code,
                count,
                0x00,
                pos_bytes[0],
                pos_bytes[1],
                pos_bytes[2],
                pos_bytes[3],
            )
        )

    # Terminator
    data.extend(b"\x00\x00\x00\x00\x00\x00\x00\x00")

    return data


def _encode_macro_slot(steps: list[object]) -> bytearray:
    """Encode a single 640-byte macro slot."""
    from tex_config.resolver import ResolvedMacroStep

    data = bytearray()
    for step in steps:
        assert isinstance(step, ResolvedMacroStep)
        op = 0x3C if step.press else 0x5C
        data.extend(struct.pack("<BBH", step.keycode, op, step.delay_ms))

    # Terminator: keycode=0, op=0xFC, delay=200
    data.extend(struct.pack("<BBH", 0x00, 0xFC, 200))

    # Pad to MACRO_SLOT_SIZE
    if len(data) < MACRO_SLOT_SIZE:
        data.extend(b"\xff" * (MACRO_SLOT_SIZE - len(data)))

    return data


def encode(resolved: ResolvedConfig) -> bytes:
    """Encode a ResolvedConfig into the CYFI binary format (.TEX file)."""
    num_profiles = 3
    num_macros = len(resolved.macros)
    num_macro_data_slots = num_macros * 3
    num_entries = num_profiles + num_macro_data_slots

    # Calculate total file size
    total_bytes = (1031 + num_macro_data_slots * 40) * 8

    # Build profile data sections first to know their sizes
    profile_data_list: list[bytearray] = []
    for profile in resolved.profiles:
        profile_data_list.append(_encode_profile(profile))

    # Header is 8 bytes, index table is num_entries * 8 bytes
    header_size = 8
    index_size = num_entries * RECORD_SIZE
    data_offset = header_size + index_size

    # Calculate offsets for each data section
    offsets: list[int] = []
    current_offset = data_offset
    for pd in profile_data_list:
        offsets.append(current_offset)
        current_offset += len(pd)

    # Macro data offsets (one slot per profile per macro)
    # (macro_num, profile_num_1based, offset)
    macro_offsets: list[tuple[int, int, int]] = []
    for macro_num in sorted(resolved.macros):
        for prof_num in range(1, 4):
            macro_offsets.append((macro_num, prof_num, current_offset))
            current_offset += MACRO_SLOT_SIZE

    # Build header
    header = bytearray(MAGIC)
    header.extend(struct.pack("<HH", 0, num_entries))

    # Build index table
    index = bytearray()
    # Profile entries
    for i, offset in enumerate(offsets):
        prof_num = i + 1
        index.extend(struct.pack("<BBBBI", 0x00, prof_num, 0x00, 0x00, offset))

    # Macro entries
    for macro_num, prof_num, offset in macro_offsets:
        index.extend(struct.pack("<BBBBI", 0x01, prof_num, macro_num, 0x00, offset))

    # Assemble all data
    result = bytearray()
    result.extend(header)
    result.extend(index)
    for pd in profile_data_list:
        result.extend(pd)

    # Macro data
    for macro_num, _prof_num, _offset in macro_offsets:
        result.extend(_encode_macro_slot(list(resolved.macros[macro_num])))

    # Pad with 0xFF to total file size
    if len(result) < total_bytes:
        result.extend(b"\xff" * (total_bytes - len(result)))

    return bytes(result)
