"""Tests for the CYFI binary encoder."""

from pathlib import Path

from tex_config.binary import encode
from tex_config.resolver import (
    ResolvedConfig,
    ResolvedMacroBinding,
    ResolvedMacroStep,
    ResolvedProfile,
)

FIXTURES = Path(__file__).parent / "fixtures"


def _first_diff(a: bytes, b: bytes) -> int | None:
    """Return the index of the first byte that differs, or None if equal."""
    for i in range(min(len(a), len(b))):
        if a[i] != b[i]:
            return i
    if len(a) != len(b):
        return min(len(a), len(b))
    return None


def _default_config() -> ResolvedConfig:
    p1 = ResolvedProfile(fn_positions={"fn1": [0x30, 0x46]})
    p2 = ResolvedProfile(fn_positions={"fn1": [0x30, 0x46]})
    p3 = ResolvedProfile(fn_positions={"fn1": [0x30, 0x46]})
    return ResolvedConfig(profiles=[p1, p2, p3])


def _caps2ctrl_config() -> ResolvedConfig:
    p1 = ResolvedProfile(
        key_changes={(0x39, 0): 0xE0},
        fn_positions={"fn1": [0x30, 0x46]},
    )
    p2 = ResolvedProfile(fn_positions={"fn1": [0x30, 0x46]})
    p3 = ResolvedProfile(fn_positions={"fn1": [0x30, 0x46]})
    return ResolvedConfig(profiles=[p1, p2, p3])


class TestEncode:
    def test_encode_returns_bytes(self) -> None:
        result = encode(_default_config())
        assert isinstance(result, bytes)

    def test_encode_starts_with_cyfi_magic(self) -> None:
        result = encode(_default_config())
        assert result[:4] == b"CYFI"

    def test_encode_default_shinobi_matches_fixture(self) -> None:
        expected = (FIXTURES / "shinobi-default.tex").read_bytes()
        result = encode(_default_config())

        pos = _first_diff(result, expected)
        if pos is not None:
            start = max(0, pos - 8)
            end = min(len(result), pos + 8)
            exp_end = min(len(expected), pos + 8)
            msg = (
                f"First diff at byte {pos} (0x{pos:04x}): "
                f"got 0x{result[pos]:02x}, expected 0x{expected[pos]:02x}\n"
                f"  Got:      {result[start:end].hex(' ')}\n"
                f"  Expected: {expected[start:exp_end].hex(' ')}\n"
                f"  Sizes: got {len(result)}, expected {len(expected)}"
            )
            assert result == expected, msg
        assert result == expected

    def test_encode_macro_bind_matches_fixture(self) -> None:
        """'s' on normal → macro_1, macro_1 = press/release 'a' at 100ms."""
        expected = (FIXTURES / "shinobi-macro-bind.tex").read_bytes()

        macro_steps = [
            ResolvedMacroStep(keycode=4, press=True, delay_ms=100),
            ResolvedMacroStep(keycode=4, press=False, delay_ms=100),
        ]

        p1 = ResolvedProfile(
            fn_positions={"fn1": [0x30, 0x46]},
            macro_bindings=[
                ResolvedMacroBinding(source_keycode=0x16, layer_index=0, macro_index=0),
            ],
        )
        p2 = ResolvedProfile(fn_positions={"fn1": [0x30, 0x46]})
        p3 = ResolvedProfile(fn_positions={"fn1": [0x30, 0x46]})

        resolved = ResolvedConfig(
            profiles=[p1, p2, p3],
            macros={0: macro_steps},
        )
        result = encode(resolved)

        pos = _first_diff(result, expected)
        if pos is not None:
            start = max(0, pos - 8)
            end = min(len(result), pos + 8)
            exp_end = min(len(expected), pos + 8)
            msg = (
                f"First diff at byte {pos} (0x{pos:04x}): "
                f"got 0x{result[pos]:02x}, expected 0x{expected[pos]:02x}\n"
                f"  Got:      {result[start:end].hex(' ')}\n"
                f"  Expected: {expected[start:exp_end].hex(' ')}\n"
                f"  Sizes: got {len(result)}, expected {len(expected)}"
            )
            assert result == expected, msg
        assert result == expected

    def test_encode_caps2ctrl_matches_fixture(self) -> None:
        expected = (FIXTURES / "shinobi-caps2ctrl.tex").read_bytes()
        result = encode(_caps2ctrl_config())

        pos = _first_diff(result, expected)
        if pos is not None:
            start = max(0, pos - 8)
            end = min(len(result), pos + 8)
            exp_end = min(len(expected), pos + 8)
            msg = (
                f"First diff at byte {pos} (0x{pos:04x}): "
                f"got 0x{result[pos]:02x}, expected 0x{expected[pos]:02x}\n"
                f"  Got:      {result[start:end].hex(' ')}\n"
                f"  Expected: {expected[start:exp_end].hex(' ')}\n"
                f"  Sizes: got {len(result)}, expected {len(expected)}"
            )
            assert result == expected, msg
        assert result == expected
