# /// script
# requires-python = ">=3.12"
# dependencies = ["scipy"]
# ///
"""EXP-003: discriminant-validity pilot for hrd v1 with reference agents (no LLMs).

Question: does hrd order the reference agents random < identity < search
(protocol §4 gate), and does success fall with R, D and rise with budget?

Run:  uv run --with-editable . scripts/hrd_reference_pilot.py [--quick]
Writes research/experiments/results/EXP-003.csv and EXP-003.json.
"""

from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

from scipy.stats import beta

from dogan.agents.harness import run_episode
from dogan.agents.hrd_reference import (
    IdentityHeuristic,
    MeetInTheMiddleSearch,
    ProgramSearch,
    RandomAgent,
    StateSearch,
)
from dogan.core.types import Outcome
from dogan.universes.hrd import HiddenRuleDiscovery

OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "results"
A, V = int(sys.argv[sys.argv.index("--A") + 1]) if "--A" in sys.argv else 3, 3
MITM = "--mitm" in sys.argv  # EXP-006b: as --wide but with the exact MITM ladder L=1..6
WIDE = "--wide" in sys.argv or MITM  # EXP-006: A=4, R=1..5 at D=1, StateSearch ladder L=1..5
CELLS = [(r, 1) for r in range(1, 6)] if WIDE else [(r, d) for r in (1, 2, 3) for d in range(1, r + 1)]
BUDGETS = (4, 8) if WIDE else (4, 8, 16)
SUFFIX = "" if A == 3 else f"-A{A}"
SUFFIX = "-mitm" if MITM else "-wide" if WIDE else SUFFIX + (
    "b" if "--length-ladder" in sys.argv else "")


def cp(k: int, n: int) -> tuple[float, float]:
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return round(lo, 3), round(hi, 3)


def agents(seed: str) -> list:
    if MITM:
        return [RandomAgent(seed), IdentityHeuristic(seed)] + [
            MeetInTheMiddleSearch(seed, max_len=k) for k in range(1, 7)]
    if WIDE:
        return [RandomAgent(seed), IdentityHeuristic(seed)] + [
            StateSearch(seed, max_len=k, max_states=500_000) for k in range(1, 6)]
    if "--length-ladder" in sys.argv:  # EXP-003b: truncation by max program length (monotone)
        return [RandomAgent(seed), IdentityHeuristic(seed)] + [
            ProgramSearch(seed, max_len=k) for k in (1, 2, 3)]
    return [RandomAgent(seed), IdentityHeuristic(seed),
            ProgramSearch(seed, max_len=3, max_programs=2_000),   # budget-truncated (RV-1)
            ProgramSearch(seed, max_len=3)]


def agent_name(ag: object) -> str:
    if isinstance(ag, MeetInTheMiddleSearch):
        return f"mitm_L{ag.max_len}"
    if isinstance(ag, StateSearch):
        return f"state_L{ag.max_len}"
    if isinstance(ag, ProgramSearch):
        if ag.max_programs:
            return "search_trunc2k"
        return f"search_L{ag.max_len}" if "--length-ladder" in sys.argv else "search"
    return str(ag.name)


def main() -> None:
    items = 10 if "--quick" in sys.argv else 40
    gen = HiddenRuleDiscovery()
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    t0 = time.time()
    for r, d in CELLS:
        for i in range(items):
            inst = gen.sample({"A": A, "V": V, "R": r, "D": d}, f"exp003-{r}-{d}-{i}")
            for b in BUDGETS:
                for ag in agents(f"{inst.instance_id[:12]}-{b}"):
                    res = run_episode(gen, inst, ag, b)
                    name = agent_name(ag)
                    rows.append({"R": r, "D": d, "budget": b, "agent": name, "item": i,
                                 "outcome": res.outcome.value,
                                 "programs_checked": getattr(ag, "programs_checked",
                                                             getattr(ag, "states_expanded",
                                                                     getattr(ag, "states", 0))),
                                 "compute_exhausted": getattr(ag, "exhausted", False)})
    with open(OUT / f"EXP-003{SUFFIX}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    summary: dict[str, dict[str, object]] = {}
    for key in sorted({(x["agent"], x["R"], x["D"], x["budget"]) for x in rows}):
        sel = [x for x in rows if (x["agent"], x["R"], x["D"], x["budget"]) == key]
        k = sum(x["outcome"] == Outcome.SUCCESS.value for x in sel)
        summary["{}|R{}D{}|B{}".format(*key)] = {"n": len(sel), "success": k,
                                                 "rate": round(k / len(sel), 3), "ci95": cp(k, len(sel))}
    meta = {"A": A, "V": V, "items_per_cell": items, "budgets": BUDGETS, "seconds": round(time.time() - t0)}
    (OUT / f"EXP-003{SUFFIX}.json").write_text(json.dumps({"meta": meta, "cells": summary}, indent=1) + "\n")
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
