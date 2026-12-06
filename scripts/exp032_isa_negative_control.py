"""Bound the independent random-program policy on sampled ISA v4 items."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import beta

from dogan.core.types import Outcome
from dogan.universes.isa import INPUTS, AlgorithmicDiscoveryV4, M

RESULTS = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"
OPTIMA = (4, 5)
ITEMS = 5
SAMPLES = 100_000
BATCH = 4096
MAX_LEN = 5


def evaluate(ops: list, programs: np.ndarray, k: int) -> np.ndarray:
    n = len(programs)
    is_affine = np.array([op[0] == "affine" for op in ops])
    a, b, c = np.array([op[1:] for op in ops], dtype=np.uint8).T
    registers = np.zeros((n, k, len(INPUTS)), dtype=np.uint8)
    registers[:, :2] = np.array(INPUTS, dtype=np.uint8).T
    row = np.arange(n)
    for opcode, dst, src in programs.transpose(1, 2, 0):
        x, y = registers[row, dst], registers[row, src]
        registers[row, dst] = np.where(is_affine[opcode, None],
                                      (a[opcode, None] * x + b[opcode, None] * y + c[opcode, None]) % M,
                                      x ^ ((y + c[opcode, None]) % M))
    return registers[:, 0]


def sample_hits(ops: list, targets: np.ndarray, k: int, key: str, length: int) -> list[int]:
    seed = int.from_bytes(hashlib.sha256(f"exp032/{key}/{length}".encode()).digest()[:16])
    rng = np.random.Generator(np.random.PCG64(seed))
    wins = np.zeros(len(targets), dtype=np.int64)
    for offset in range(0, SAMPLES, BATCH):
        n = min(BATCH, SAMPLES - offset)
        code = rng.integers(0, len(ops) * k * k, (n, length))
        opcode, operands = divmod(code, k * k)
        dst, src = divmod(operands, k)
        outputs = evaluate(ops, np.stack([opcode, dst, src], axis=2), k)
        wins += (outputs[:, None] == targets).all(axis=2).sum(axis=0)
    return [int(n) for n in wins]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=RESULTS)
    args = parser.parse_args()
    gen = AlgorithmicDiscoveryV4()
    intervals = 2 * ITEMS * sum(MAX_LEN - o + 1 for o in OPTIMA)
    quantile = 1 - 0.05 / intervals
    cells = {}
    for optimum in OPTIMA:
        params = {"K": 3, "N": 3, "O": optimum}
        rows = []
        for i in range(ITEMS):
            seed = f"exp032-o{optimum}-{i}"
            inst = gen.sample(params, seed)
            if inst.content_hash() != gen.sample(params, seed).content_hash():
                raise ValueError(f"{seed}: nondeterministic generator")
            if not inst.certificate.solvable or inst.certificate.optimum != optimum:
                raise ValueError(f"{seed}: requested optimum is not certified")
            names = inst.public["opcodes"]
            known = [[[names[op], dst, src] for op, dst, src in prog] for prog in inst.hidden["planted_all"]]
            if gen.verify(inst, known) is not Outcome.SUCCESS or gen.verify(inst, known[::-1]) is not Outcome.FAIL:
                raise ValueError(f"{seed}: failed planted or swapped verifier check")
            targets = np.array(inst.hidden["targets"], dtype=np.uint8)
            hits = {length: sample_hits(inst.hidden["ops"], targets, params["K"], inst.instance_id, length)
                    for length in range(optimum, MAX_LEN + 1)}
            uppers = [sum(float(beta.ppf(quantile, k + 1, SAMPLES - k)) if k < SAMPLES else 1.0
                          for k in counts) / MAX_LEN for counts in zip(*hits.values(), strict=True)]
            rows.append({"seed": seed, "instance_id": inst.instance_id, "hits": hits,
                         "target_upper": uppers, "independent_pair_upper": uppers[0] * uppers[1]})
        maximum = max(row["independent_pair_upper"] for row in rows)
        cells[f"O{optimum}"] = {"items": rows, "max_upper": maximum, "pass_sampled_threshold": maximum <= 1e-4}
    summary = {"generator_version": gen.version, "draws_per_length_item": SAMPLES,
               "simultaneous_confidence": 0.95, "bonferroni_intervals": intervals, "cells": cells}
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "EXP-032.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
