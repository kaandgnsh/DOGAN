"""Audit generator size features while holding the other parameters fixed."""

from __future__ import annotations

import argparse
import csv
import json
from itertools import pairwise
from pathlib import Path

from scipy.stats import fisher_exact

from dogan.agents.harness import run_episode
from dogan.agents.hrd_reference import MeetInTheMiddleSearch
from dogan.agents.isa_reference import InferAndSearch, run_isa_episode
from dogan.agents.xfer_reference import StateMergeLearner, run_xfer_episode
from dogan.core.types import Outcome
from dogan.universes.hrd import HiddenRuleDiscovery
from dogan.universes.isa import AlgorithmicDiscoveryV4
from dogan.universes.xfer import StructuralTransferV2

RESULTS = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"
DEFAULT_ITEMS = 60
PATHS = (
    ("hrd", "A", (3, 4, 5), {"V": 3, "R": 2, "D": 1}, 8),
    ("hrd", "V", (2, 3, 4), {"A": 4, "R": 2, "D": 1}, 8),
    ("isa", "K", (2, 3, 4), {"N": 3, "O": 2}, 24),
    ("isa", "N", (2, 3, 4), {"K": 3, "O": 2}, 24),
    ("xfer", "A", (2, 3), {"S": 4, "Dd": 1}, 16),
    ("xfer", "A", (2, 3), {"S": 4, "Dd": 1}, 32),
)
FOLLOW_UP = (
    ("hrd", "D", (1, 2, 3), {"A": 4, "V": 3, "R": 3}, 4),
    ("hrd", "D", (1, 2, 3), {"A": 4, "V": 3, "R": 3}, 8),
    ("isa", "K", (2, 3, 4), {"N": 3, "O": 2}, 12),
)
DEPTH_REPLICATION = tuple(path for path in FOLLOW_UP if path[0] == "hrd")
GENERATORS = {g.id: g for g in (HiddenRuleDiscovery(), AlgorithmicDiscoveryV4(), StructuralTransferV2())}


def measure(family: str, params: dict[str, int], budget: int, seed_prefix: str,
            items: int) -> list[dict]:
    gen = GENERATORS[family]
    key = ",".join(f"{k}={v}" for k, v in sorted(params.items()))
    rows = []
    for i in range(items):
        seed = f"{seed_prefix}-{family}-{key}-{i}"
        inst = gen.sample(params, seed)
        if isinstance(gen, HiddenRuleDiscovery):
            agent = MeetInTheMiddleSearch(seed, max_len=params["R"])
            episode = run_episode(gen, inst, agent, budget)
            if agent.exhausted:
                raise ValueError(f"{seed}: HRD reference exhausted its compute cap")
        elif isinstance(gen, AlgorithmicDiscoveryV4):
            reference = InferAndSearch(seed, probes=24, max_len=2, max_states=1_500_000, fast=True)
            episode = run_isa_episode(gen, inst, reference, budget)
        else:
            episode = run_xfer_episode(gen, inst, StateMergeLearner(), budget)
        rows.append({"family": family, "params": key, "budget": budget, "seed": seed,
                     "instance_id": inst.instance_id, "outcome": episode.outcome.value,
                     "experiments_used": episode.experiments_used})
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=RESULTS)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--follow-up", action="store_true", help="run the independent EXP-031 audit")
    mode.add_argument("--depth-replication", action="store_true", help="run the larger EXP-035 depth audit")
    args = parser.parse_args()
    if args.depth_replication:
        paths, exp_id, items = DEPTH_REPLICATION, "EXP-035", 600
    elif args.follow_up:
        paths, exp_id, items = FOLLOW_UP, "EXP-031", DEFAULT_ITEMS
    else:
        paths, exp_id, items = PATHS, "EXP-030", DEFAULT_ITEMS
    seed_prefix = exp_id.lower().replace("-", "")
    cache = {}
    reports = {}
    for family, axis, levels, fixed, budget in paths:
        cells = []
        for level in levels:
            params = {**fixed, axis: level}
            key = (family, tuple(sorted(params.items())), budget)
            if key not in cache:
                cache[key] = measure(family, params, budget, seed_prefix, items)
            rows = cache[key]
            cells.append({"level": level, "n": len(rows),
                          "wins": sum(r["outcome"] == Outcome.SUCCESS for r in rows),
                          "invalid": sum(r["outcome"] == Outcome.INVALID_INTERFACE for r in rows)})
        adjacent = []
        for lower, higher in pairwise(cells):
            a, b = lower["wins"], higher["wins"]
            p = fisher_exact([[a, items - a], [b, items - b]]).pvalue
            adjacent.append({"from": lower["level"], "to": higher["level"],
                             "difference": (b - a) / items, "fisher_p_two_sided": float(p)})
        reports[f"{family}|{axis}|B{budget}"] = {"fixed": fixed, "cells": cells, "adjacent": adjacent}

    comparisons = sorted((c for path in reports.values() for c in path["adjacent"]),
                         key=lambda c: c["fisher_p_two_sided"])
    corrected = 0.0
    for i, c in enumerate(comparisons):
        corrected = min(1.0, max(corrected, (len(comparisons) - i) * c["fisher_p_two_sided"]))
        c["holm_p"] = corrected
    args.out_dir.mkdir(parents=True, exist_ok=True)
    with (args.out_dir / f"{exp_id}.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(next(iter(cache.values()))[0]))
        writer.writeheader()
        for rows in cache.values():
            writer.writerows(rows)
    (args.out_dir / f"{exp_id}.json").write_text(json.dumps(reports, indent=2) + "\n")


if __name__ == "__main__":
    main()
