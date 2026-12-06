# /// script
# requires-python = ">=3.12"
# dependencies = ["scipy"]
# ///
"""EXP-007: discriminant-validity pilot for isa v1 with reference agents (no LLMs).

Agents: random program; InferAndSearch with a probe ladder p = 1, 2, 4, 8
experiments per opcode (budget = p * N). Path: planted length P = 2..5 at K = 3, N = 3.
Run:  uv run --with-editable . scripts/isa_reference_pilot.py [--quick]
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from scipy.stats import beta

from dogan.agents.isa_reference import InferAndSearch, RandomProgram, run_isa_episode
from dogan.universes.isa import AlgorithmicDiscovery, AlgorithmicDiscoveryV2, AlgorithmicDiscoveryV4

OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "results"
K, N = 3, 3
V4B = "--v4b" in sys.argv  # EXP-013b: as --v4 with 40 items/O and a p16 rung (power)
V4 = "--v4" in sys.argv or V4B  # EXP-013: isa v4 (two targets, fast certifier), O = 2..5
V2 = "--v2" in sys.argv or V4  # EXP-008: isa v2, path = certified optimum O
PATH = (2, 3, 4, 5) if V4 else (2, 3, 4) if V2 else (2, 3, 4, 5)
FEAT = "O" if V2 else "P"
NAME = ("EXP-013b" if V4B else "EXP-013" if V4 else "EXP-008" if V2 else "EXP-007")
SEED_PREFIX = NAME.lower().replace("-", "")  # "exp007" as used by the committed EXP-007 run
PROBES = (4, 8, 16) if "--v4b" in sys.argv else (1, 2, 4, 8)


def cp(k: int, n: int) -> list[float]:
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return [round(lo, 3), round(hi, 3)]


def main() -> None:
    items = 8 if "--quick" in sys.argv else 40 if V4B else 20 if V4 else 30
    gen = AlgorithmicDiscoveryV4() if V4 else AlgorithmicDiscoveryV2() if V2 else (
        AlgorithmicDiscovery())
    rows = []
    for p in PATH:
        print(f"{FEAT}={p}", file=sys.stderr, flush=True)  # progress
        for i in range(items):
            inst = gen.sample({"K": K, "N": N, FEAT: p}, f"{SEED_PREFIX}-{p}-{i}")
            agents = [(RandomProgram(inst.instance_id[:12]), 0)] + [
                (InferAndSearch(inst.instance_id[:12], probes=q, fast=V4,
                                max_states=1_500_000 if V4 else 300_000),
                 q * N) for q in PROBES]
            for ag, budget in agents:
                r = run_isa_episode(gen, inst, ag, budget)
                rows.append({FEAT: p, "item": i, "agent": ag.name, "budget": budget,
                             "outcome": r.outcome.value, "experiments_used": r.experiments_used,
                             "program_length": r.program_length, "quality": r.quality,
                             "optimum": inst.certificate.optimum})
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"{NAME}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    summary = {}
    for key in sorted({(r["agent"], r[FEAT]) for r in rows}):
        sel = [r for r in rows if (r["agent"], r[FEAT]) == key]
        k = sum(r["outcome"] == "success" for r in sel)
        qs = [r["quality"] for r in sel if r["quality"] is not None]
        summary[f"{key[0]}|{FEAT}{key[1]}"] = {
            "n": len(sel), "success": k, "ci95": cp(k, len(sel)),
            "mean_quality": round(sum(qs) / len(qs), 3) if qs else None}
    (OUT / f"{NAME}.json").write_text(json.dumps({"K": K, "N": N, "items": items,
                                                  "cells": summary}, indent=1) + "\n")
    for k, v in summary.items():
        print(k, f'{v["success"]}/{v["n"]}', v["ci95"], v["mean_quality"])


if __name__ == "__main__":
    main()
