"""Local no-experience reference control for the H2 split conditions."""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import replace
from itertools import product
from pathlib import Path

import numpy as np

from dogan.agents.harness import run_episode
from dogan.agents.hrd_reference import MeetInTheMiddleSearch
from dogan.core.rng import DetRNG
from dogan.core.splits import (
    apply_skin,
    assign_split,
    hrd_skin,
    hrd_skin_map,
    hrd_structure_signature,
)
from dogan.core.types import Instance, Outcome
from dogan.universes.hrd import HiddenRuleDiscovery

RESULTS = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"
GROUPS = (("seen", 0.6), ("held_out", 0.4))
BLOCKS = 60
BUDGET = 8


def split(inst: Instance, salt: str) -> str:
    return assign_split(hrd_structure_signature(inst), salt, GROUPS)


def sample_group(gen: HiddenRuleDiscovery, params: dict[str, int], prefix: str,
                 group: str, salt: str) -> Instance:
    for attempt in range(200):
        inst = gen.sample(params, f"{prefix}-{group}-{attempt}")
        if split(inst, salt) == group:
            return inst
    raise ValueError(f"{prefix}: failed to sample a program from {group}")


def requery(gen: HiddenRuleDiscovery, inst: Instance, space: list[tuple[int, ...]], seed: str) -> Instance:
    seen = {tuple(x) for x in gen.queries(inst)}
    fresh = DetRNG(f"exp025/requery/{seed}").sample(
        [x for x in space if x not in seen], inst.public["n_queries"],
    )
    answers = [gen.observe(inst, x) for x in fresh]
    if any(value is None for value in answers):
        raise ValueError(f"{seed}: invalid generated queries")
    return replace(inst, seed=f"{inst.seed}/requery:{seed}",
                   hidden=dict(inst.hidden, queries=[list(q) for q in fresh],
                               answers=[list(a) for a in answers if a is not None]))


def checked_skin(gen: HiddenRuleDiscovery, inst: Instance, space: list[tuple[int, ...]], seed: str) -> Instance:
    skin = hrd_skin(inst, seed)
    a_map, shift = hrd_skin_map(inst, seed)
    v = inst.public["V"]
    if hrd_structure_signature(skin) != hrd_structure_signature(inst):
        raise ValueError(f"{seed}: skin changed the signature")
    for x in space:
        original = gen.observe(inst, x)
        transformed = gen.observe(skin, apply_skin(x, a_map, shift, v))
        if original is None or transformed != tuple(apply_skin(original, a_map, shift, v)):
            raise ValueError(f"{seed}: skin changed behavior at {x}")
    return skin


def summarize(rows: list[dict], cell: str, experiment: str) -> dict:
    arms = {name: [row for row in rows if row["condition"] == name]
            for name in ("seed", "skin", "structure")}
    wins = {name: np.array([int(row["outcome"] == Outcome.SUCCESS) for row in sample])
            for name, sample in arms.items()}
    result = {"conditions": {name: {"wins": int(wins[name].sum()), "n": len(sample),
                                    "signatures": len({row["signature"] for row in sample})}
                             for name, sample in arms.items()}}
    rng = DetRNG(f"{experiment}/bootstrap/{cell}")
    draws = np.array([[rng.randbelow(BLOCKS) for _ in range(BLOCKS)] for _ in range(2000)])
    gaps = {}
    for a, b in (("seed", "skin"), ("seed", "structure"), ("skin", "structure")):
        delta = wins[a] - wins[b]
        gaps[f"{a}-{b}"] = {"rate_difference": float(delta.mean()),
                            "ci95_paired": np.percentile(delta[draws].mean(axis=1), [2.5, 97.5]).tolist()}
    result["gaps"] = gaps
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=RESULTS)
    parser.add_argument("--replicate", action="store_true", help="use the EXP-026 public partition")
    args = parser.parse_args()
    experiment = "exp026" if args.replicate else "exp025"
    salt = f"{experiment}-public-development"
    exp_id = experiment.upper().replace("EXP", "EXP-")
    gen = HiddenRuleDiscovery()
    rows = []
    report = {}
    space = list(product(range(3), repeat=4))
    for r, d in ((2, 1), (3, 2)):
        params = {"A": 4, "V": 3, "R": r, "D": d}
        cell = f"R{r}D{d}"
        cell_rows = []
        for i in range(BLOCKS):
            prefix = f"{experiment}-{cell}-{i}"
            anchor = sample_group(gen, params, prefix, "seen", salt)
            seed_inst = requery(gen, anchor, space, prefix)
            skin_inst = checked_skin(gen, seed_inst, space, prefix)
            novel = sample_group(gen, params, prefix, "held_out", salt)
            for name, inst in (("seed", seed_inst), ("skin", skin_inst), ("structure", novel)):
                agent = MeetInTheMiddleSearch(prefix, max_len=r)
                episode = run_episode(gen, inst, agent, BUDGET)
                cell_rows.append({"cell": cell, "block": i, "condition": name, "seed": inst.seed,
                                  "instance_id": inst.instance_id, "signature": hrd_structure_signature(inst),
                                  "partition": split(inst, salt), "outcome": episode.outcome.value,
                                  "experiments_used": episode.experiments_used, "search_exhausted": agent.exhausted})
        rows.extend(cell_rows)
        report[cell] = summarize(cell_rows, cell, experiment)
    seen = {row["signature"] for row in rows if row["partition"] == "seen"}
    held_out = {row["signature"] for row in rows if row["partition"] == "held_out"}
    if seen & held_out or any(row["search_exhausted"] for row in rows):
        raise ValueError("overlapping partitions or exhausted reference search")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    with (args.out_dir / f"{exp_id}.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (args.out_dir / f"{exp_id}.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
