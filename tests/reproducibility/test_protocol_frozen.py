"""The frozen protocol must never change (RD-020). Amend via protocols/ERRATA_v0.1.md."""

import hashlib
from pathlib import Path

FROZEN = {"PROTOCOL_v0.1.md": "286fa8a03030beb77c85560e51e243759308cbe174ea4e70bd783e096465d738"}


def test_frozen_protocols_unchanged():
    root = Path(__file__).resolve().parents[2] / "protocols"
    for name, digest in FROZEN.items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name
