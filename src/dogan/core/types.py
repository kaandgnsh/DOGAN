"""Core data objects shared by every generator family (THEORY.md §3)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any, Literal

from dogan.core.canon import canonical_json, sha256_hex

FeatureKind = Literal["size", "composition", "noise", "budget"]
Split = Literal["development", "calibration", "public_practice", "validation", "private_test"]
HoldoutLevel = Literal["seed", "skin", "structure", "generator"]


class Outcome(StrEnum):
    SUCCESS = "success"
    FAIL = "fail"
    INVALID_INTERFACE = "invalid_interface"  # kept apart from capability failures (OQ-3)


@dataclass(frozen=True)
class Feature:
    """A declared difficulty feature. `monotone` = +1 means larger is assumed harder."""

    name: str
    kind: FeatureKind
    low: int
    high: int
    monotone: int = 1

    def __post_init__(self) -> None:
        if self.low > self.high or self.monotone not in (-1, 1):
            raise ValueError(f"bad feature declaration: {self}")


@dataclass(frozen=True)
class Certificate:
    """What is *known* about an instance at generation time. None = not known; never guessed.

    n_steps_lower/upper bound the minimum number of interactions needed by any
    agent (information-theoretic lower bound, constructive upper bound).
    p_win_random is the probability that the uniform random policy succeeds.
    """

    solvable: bool
    method: str
    n_steps_lower: int | None = None
    n_steps_upper: int | None = None
    p_win_random: float | None = None
    optimum: float | None = None
    bound_lower: float | None = None
    bound_upper: float | None = None

    def __post_init__(self) -> None:
        lo, hi = self.n_steps_lower, self.n_steps_upper
        if lo is not None and hi is not None and lo > hi:
            raise ValueError("certificate: n_steps_lower > n_steps_upper")
        if self.p_win_random is not None and not 0.0 <= self.p_win_random <= 1.0:
            raise ValueError("certificate: p_win_random outside [0, 1]")


@dataclass(frozen=True)
class Instance:
    """One generated item. `public` is shown to the system; `hidden` never is."""

    generator_id: str
    generator_version: str
    params: dict[str, int]
    seed: str
    public: dict[str, Any]
    hidden: dict[str, Any] = field(repr=False)
    certificate: Certificate

    @property
    def instance_id(self) -> str:
        return sha256_hex(canonical_json({
            "g": self.generator_id, "v": self.generator_version,
            "p": self.params, "s": self.seed,
        }))

    def content_hash(self) -> str:
        """Hash of the full instance, used by determinism tests and manifests."""
        return sha256_hex(canonical_json({
            "id": self.instance_id, "public": self.public, "hidden": self.hidden,
            "cert": asdict(self.certificate),
        }))
