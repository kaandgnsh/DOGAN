"""Split machinery for the generalisation hierarchy (protocol §3, C2, H2).

Levels, from weakest to strongest novelty:
  seed       new random instance of a seen generator and seen structure class
  skin       same hidden structure, different surface (renamed/permuted symbols)
  structure  structure class never used in training/calibration (disjoint signatures)
generator  a generator variant never used before (for example hrd-set)

`assign_split` maps any key (an instance id, or a structure signature) to a named split
deterministically by hashing, with a public salt per protocol version. A private test
split uses a private salt held outside the repository (AD-005), so membership cannot be
predicted from public information.
"""

from __future__ import annotations

import hashlib
from collections.abc import Sequence

from dogan.core.canon import canonical_json
from dogan.core.rng import DetRNG
from dogan.core.types import Instance
from dogan.universes.hrd import grammar_of

DEFAULT_SPLITS: tuple[tuple[str, float], ...] = (
    ("development", 0.2), ("calibration", 0.2), ("validation", 0.2), ("test", 0.4))


def assign_split(key: str, salt: str,
                 splits: Sequence[tuple[str, float]] = DEFAULT_SPLITS) -> str:
    total = sum(w for _, w in splits)
    if total <= 0 or any(w < 0 for _, w in splits):
        raise ValueError("split weights must be non-negative and sum to > 0")
    h = int.from_bytes(hashlib.sha256(f"{salt}\x00{key}".encode()).digest()[:8], "big")
    u = h / 2 ** 64 * total
    acc = 0.0
    for name, w in splits:
        acc += w
        if u < acc:
            return name
    return splits[-1][0]


# ---------------------------------------------------------------- hrd specifics

def hrd_structure_signature(inst: Instance) -> str:
    """Canonical signature of an hrd program's structure, invariant to the skin.

    Two programs share a signature iff they have the same rule-dependency graph
    (rule j depends on i < j when t_i == c_j), the same pattern of which rules share
    condition/target attributes, and the same increments or relative assignment values.
    Attribute identities and absolute value labels are abstracted away.
    """
    rules = [tuple(r) for r in inst.hidden["rules"]]
    attr_ids: dict[int, int] = {}

    def aid(x: int) -> int:
        return attr_ids.setdefault(x, len(attr_ids))

    grammar = grammar_of(inst.public)
    origin = rules[0][3] if grammar == "set" and rules else 0
    modulus = inst.params["V"]
    body = [(aid(c), aid(t), (k - origin) % modulus) for c, _v, t, k in rules]
    deps = sorted((i, j) for j, (cj, *_rest) in enumerate(rules)
                  for i in range(j) if rules[i][2] == cj)
    payload = {"A": inst.params["A"], "V": modulus, "rules": body, "deps": deps}
    if grammar != "inc":
        payload["grammar"] = grammar
    return hashlib.sha256(canonical_json(payload)).hexdigest()[:16]


def hrd_skin_map(inst: Instance, seed: str) -> tuple[list[int], int]:
    """(attribute permutation, value rotation) used by hrd_skin; never the identity."""
    a, v = inst.public["A"], inst.public["V"]
    rng = DetRNG(f"hrd-skin/{inst.instance_id}/{seed}")
    perm = list(range(a))  # old attribute i -> new position perm[i]
    rng.shuffle(perm)
    shift = rng.randbelow(v)
    if shift == 0 and perm == list(range(a)):
        shift = 1
    return perm, shift


def apply_skin(x: Sequence[int], perm: list[int], shift: int, v: int) -> list[int]:
    out = [0] * len(x)
    for i, val in enumerate(x):
        out[perm[i]] = (val + shift) % v
    return out


def hrd_skin(inst: Instance, seed: str) -> Instance:
    """Isomorphic copy of an hrd instance under a new surface (skin-level novelty).

    Attributes are permuted and values are rotated (x -> x + s mod V). The rotation
    leaves increments unchanged and shifts assignment constants. The transformed
    program acts consistently on transformed queries and answers.
    """
    v = inst.public["V"]
    perm, shift = hrd_skin_map(inst, seed)

    def vec(x: Sequence[int]) -> list[int]:
        return apply_skin(x, perm, shift, v)

    assignment_shift = shift if grammar_of(inst.public) == "set" else 0
    rules = [[perm[c], (val + shift) % v, perm[t], (k + assignment_shift) % v]
             for c, val, t, k in inst.hidden["rules"]]
    hidden = {"rules": rules,
              "queries": [vec(q) for q in inst.hidden["queries"]],
              "answers": [vec(y) for y in inst.hidden["answers"]]}
    return Instance(generator_id=inst.generator_id, generator_version=inst.generator_version,
                    params=dict(inst.params), seed=f"{inst.seed}/skin:{seed}",
                    public=dict(inst.public), hidden=hidden, certificate=inst.certificate)
