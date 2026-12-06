"""Commit-reveal for private seeds (AD-005).

Only commitments are published (in Git). Secrets live outside the repository
under $XDG_DATA_HOME/dogan/private (mode 0600) until a reveal.
"""

from __future__ import annotations

import hmac
import os
import secrets
from pathlib import Path

from dogan.core.canon import sha256_hex


def commit(secret: bytes, nonce: bytes | None = None) -> tuple[str, bytes]:
    """Return (commitment_hex, nonce). The nonce stops brute-forcing low-entropy secrets."""
    nonce = secrets.token_bytes(32) if nonce is None else nonce
    if len(nonce) < 16:
        raise ValueError("nonce too short")
    return sha256_hex(b"dogan-commit-v1\x00" + nonce + secret), nonce


def verify_reveal(commitment_hex: str, secret: bytes, nonce: bytes) -> bool:
    expected, _ = commit(secret, nonce)
    return hmac.compare_digest(expected, commitment_hex)


def private_dir() -> Path:
    base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    path = base / "dogan" / "private"
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    return path


def new_private_seed(label: str) -> str:
    """Create a secret seed file (0600) and return its public commitment."""
    if not label.replace("-", "").replace("_", "").isalnum():
        raise ValueError("label must be alphanumeric with - or _")
    target = private_dir() / f"{label}.seed"
    if target.exists():
        raise FileExistsError(f"refusing to overwrite private seed {target}")
    seed, nonce = secrets.token_bytes(32), secrets.token_bytes(32)
    digest, _ = commit(seed, nonce)
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(f"{seed.hex()} {nonce.hex()}\n")
    return digest
