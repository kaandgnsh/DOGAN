"""Compare ISA reference rankings with and without exact optimum metadata."""

from __future__ import annotations

import argparse
import csv
import json
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from typing import Any

import numpy as np

from dogan.agents.isa_reference import InferAndSearch, Run, run_isa_episode
from dogan.core.rng import DetRNG
from dogan.core.types import Outcome
from dogan.universes.isa import AlgorithmicDiscoveryV4

RESULTS = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"
PROBES = (4, 8, 16)
OPTIMA = (2, 3, 4)
ITEMS = 20
DRAWS = 2000


class RecordedSearch(InferAndSearch):
    submission: list[Any] | None = None

    def solve(self, public: dict[str, Any], ex: Any, budget: int,
              experiment: Run) -> list[Any] | None:
        self.submission = super().solve(public, ex, budget, experiment)
        return self.submission


def score(lengths: list[int], baselines: list[int]) -> Fraction:
    if not lengths:
        return Fraction(0)
    return sum(Fraction(ref, length) for ref, length in zip(baselines, lengths, strict=True)) / len(lengths)


def ranking(scores: dict[int, Fraction]) -> list[list[int]]:
    levels = sorted(set(scores.values()), reverse=True)
    return [[p for p in PROBES if scores[p] == level] for level in levels]


def report(scores: dict[int, list[tuple[Fraction, Fraction]]]) -> dict:
    exact = {p: sum(scores[p][i][0] for i in range(len(scores[p]))) / len(scores[p]) for p in PROBES}
    masked = {p: sum(scores[p][i][1] for i in range(len(scores[p]))) / len(scores[p]) for p in PROBES}
    return {"means_exact": {p: float(s) for p, s in exact.items()},
            "means_masked": {p: float(s) for p, s in masked.items()},
            "rank_exact": ranking(exact), "rank_masked": ranking(masked),
            "same_rank": ranking(exact) == ranking(masked)}


def confidence(scores: dict[int, list[tuple[Fraction, Fraction]]]) -> dict:
    rng = DetRNG("exp023/stratified-bootstrap")
    draws = np.array([[cell * ITEMS + rng.randbelow(ITEMS) for cell in range(len(OPTIMA))
                       for _ in range(ITEMS)] for _ in range(DRAWS)])
    intervals = {}
    for a, b in combinations(PROBES, 2):
        delta = np.array(scores[b], dtype=float) - np.array(scores[a], dtype=float)
        limits = np.percentile(delta[draws].mean(axis=1), [2.5, 97.5], axis=0)
        intervals[f"p{b}-p{a}"] = {"exact": limits[:, 0].tolist(), "masked": limits[:, 1].tolist()}
    return intervals


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=RESULTS)
    args = parser.parse_args()

    gen = AlgorithmicDiscoveryV4()
    rows = []
    scores: dict[int, list[tuple[Fraction, Fraction]]] = {p: [] for p in PROBES}
    for o, i in product(OPTIMA, range(ITEMS)):
        seed = f"exp023-o{o}-{i}"
        inst = gen.sample({"K": 3, "N": 3, "O": o}, seed)
        names = inst.public["opcodes"]
        planted = [[[names[op], dst, src] for op, dst, src in prog]
                   for prog in inst.hidden["planted_all"]]
        if gen.verify(inst, planted) is not Outcome.SUCCESS or inst.certificate.optimum != o:
            raise ValueError(f"{seed}: inconsistent certificate or planted solution")
        bounds = [len(prog) for prog in planted]
        for p in PROBES:
            agent = RecordedSearch(seed, probes=p, max_len=5, max_states=1_500_000, fast=True)
            episode = run_isa_episode(gen, inst, agent, budget=3 * p)
            lengths = [len(prog) for prog in agent.submission] if episode.outcome is Outcome.SUCCESS else []
            exact = score(lengths, [o] * len(planted))
            masked = score(lengths, bounds)
            scores[p].append((exact, masked))
            rows.append({"seed": seed, "instance_id": inst.instance_id, "optimum": o, "probes": p,
                         "experiments_used": episode.experiments_used, "outcome": episode.outcome.value,
                         "length_1": lengths[0] if lengths else None, "length_2": lengths[1] if lengths else None,
                         "bound_1": bounds[0], "bound_2": bounds[1], "exact": str(exact), "masked": str(masked)})

    summary = {"pooled": report(scores), "bootstrap_95": confidence(scores),
               "by_optimum": {o: report({p: scores[p][i * ITEMS:(i + 1) * ITEMS] for p in PROBES})
                              for i, o in enumerate(OPTIMA)}}
    args.out_dir.mkdir(parents=True, exist_ok=True)
    with (args.out_dir / "EXP-023.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (args.out_dir / "EXP-023.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
