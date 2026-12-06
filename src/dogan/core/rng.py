"""Deterministic, Python-version-independent random numbers.

`random.Random` keeps `random()` stable across versions but not the
algorithms behind `randrange`/`choice`/`shuffle`. Generated benchmark
instances must be byte-identical forever for a given (generator, version,
params, seed), so DOGAN derives all randomness from SHA-256 in counter mode.
Not intended for cryptographic use; secrecy of private seeds comes from
`dogan.integrity.commit`, not from this class.
"""

from __future__ import annotations

import hashlib
from collections.abc import MutableSequence, Sequence
from typing import TypeVar

T = TypeVar("T")


class DetRNG:
    __slots__ = ("_key", "_counter", "_buf")

    def __init__(self, seed: bytes | str) -> None:
        key = seed.encode("utf-8") if isinstance(seed, str) else bytes(seed)
        self._key = hashlib.sha256(b"dogan-rng-v1\x00" + key).digest()
        self._counter = 0
        self._buf = b""

    def derive(self, label: str) -> DetRNG:
        """Independent child stream; order of derivations does not matter."""
        return DetRNG(self._key + b"/" + label.encode("utf-8"))

    def _bytes(self, n: int) -> bytes:
        while len(self._buf) < n:
            self._buf += hashlib.sha256(self._key + self._counter.to_bytes(8, "big")).digest()
            self._counter += 1
        out, self._buf = self._buf[:n], self._buf[n:]
        return out

    def randbelow(self, n: int) -> int:
        """Uniform integer in [0, n) by rejection sampling (no modulo bias)."""
        if n <= 0:
            raise ValueError("n must be positive")
        if n == 1:
            return 0
        k = (n - 1).bit_length()
        nbytes = (k + 7) // 8
        mask = (1 << k) - 1
        while True:
            r = int.from_bytes(self._bytes(nbytes), "big") & mask
            if r < n:
                return r

    def randint(self, lo: int, hi: int) -> int:
        """Uniform integer in [lo, hi] inclusive."""
        if hi < lo:
            raise ValueError("hi < lo")
        return lo + self.randbelow(hi - lo + 1)

    def random(self) -> float:
        """Uniform float in [0, 1) with 53 random bits."""
        return (int.from_bytes(self._bytes(7), "big") >> 3) / float(1 << 53)

    def choice(self, seq: Sequence[T]) -> T:
        if not seq:
            raise IndexError("choice from empty sequence")
        return seq[self.randbelow(len(seq))]

    def shuffle(self, seq: MutableSequence[T]) -> None:
        """Fisher-Yates, in place."""
        for i in range(len(seq) - 1, 0, -1):
            j = self.randbelow(i + 1)
            seq[i], seq[j] = seq[j], seq[i]

    def sample(self, seq: Sequence[T], k: int) -> list[T]:
        if not 0 <= k <= len(seq):
            raise ValueError("sample larger than population")
        pool = list(seq)
        self.shuffle(pool)
        return pool[:k]
