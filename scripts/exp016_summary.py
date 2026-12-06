"""Verify and summarize the Q2 OpenRouter pilot checkpoints (EXP-016)."""

from __future__ import annotations

import argparse
import json
import sys
from contextlib import redirect_stdout
from dataclasses import asdict
from pathlib import Path

from scipy.stats import binomtest

from dogan.agents.llm_core import HARNESS_VERSION
from dogan.cli import cmd_verify
from dogan.core.types import Outcome
from dogan.statistics.frontier import frontier

RESULTS = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"
MODEL = "free:openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"


def read_cell(path: Path, a: int, r: int, prefix: str, n: int) -> list[dict]:
    if not path.exists():
        return []
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    expected = {"model": MODEL, "family": "hrd", "generator_version": "1",
                "params": {"A": a, "R": r, "V": 3, "D": 1}, "budget": 8,
                "split": "development", "prompt_version": "1",
                "harness_version": HARNESS_VERSION}
    seeds = {f"{prefix}-{i}" for i in range(n)}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError(f"{path.name}: expected an episode object")
        for key, value in expected.items():
            if row.get(key) != value:
                raise ValueError(f"{path.name}: unexpected {key}")
        if row["seed"] not in seeds:
            raise ValueError(f"{path.name}: unexpected or duplicate seed {row['seed']!r}")
        seeds.remove(row["seed"])
    with redirect_stdout(sys.stderr):
        if cmd_verify(str(path)) != 0:
            raise ValueError(f"{path.name}: episode verification failed")
    return rows


def pilot_counts(rows: list[dict]) -> dict:
    n = len(rows)
    successes = sum(row["outcome"] == Outcome.SUCCESS for row in rows)
    interval = list(binomtest(successes, n).proportion_ci(method="exact")) if n else None
    used = sum(row["experiments_used"] for row in rows)
    repeated = used - sum(row["distinct_experiments"] for row in rows)
    return {"n": n, "successes": successes, "ci95_exact": interval,
            "invalid_interface": sum(row["outcome"] == Outcome.INVALID_INTERFACE for row in rows),
            "malformed_turns": sum(row["malformed_turns"] for row in rows),
            "repeated_experiments": repeated, "experiments_used": used,
            "redundancy": repeated / used if used else None}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=RESULTS)
    parser.add_argument("--fit", action="store_true",
                        help="fit the completed pilot after reviewing the canary results")
    args = parser.parse_args()

    try:
        cells = {r: read_cell(args.results / f"EXP-016-hrd-r{r}.jsonl", 4, r, f"q2-hrd-r{r}", 10)
                 for r in range(1, 6)}
        canaries = {}
        for path in sorted(args.results.glob("EXP-016-canary-*.jsonl")):
            date = path.stem.removeprefix("EXP-016-canary-")
            rows = read_cell(path, 3, 2, "q1-canary-hrd", 3)
            canaries[date] = {row["seed"]: {key: row[key] for key in (
                "outcome", "malformed_turns", "experiments_used", "distinct_experiments",
                "output_tokens")}
                for row in rows}
        dates = sorted({row["started_at"][:10] for rows in cells.values() for row in rows})
        missing_canaries = [date for date in dates if len(canaries.get(date, {})) < 3]
        summary = {"model": MODEL, "trains_on_inputs": None, "pilot_dates": dates,
                   "cells": {r: pilot_counts(rows) for r, rows in cells.items()},
                   "canaries": canaries, "dates_without_complete_canaries": missing_canaries}
        if args.fit:
            if any(len(rows) != 10 for rows in cells.values()) or missing_canaries:
                raise ValueError("frontier fit requires 50 verified pilot rows and complete daily canaries")
            x = [float(r) for r, rows in cells.items() for _ in rows]
            y = [int(row["outcome"] == Outcome.SUCCESS) for rows in cells.values() for row in rows]
            summary["frontier"] = {tau: asdict(frontier(x, y, tau=tau))
                                   for tau in (0.8, 0.5, 0.7, 0.9)}
    except (OSError, KeyError, TypeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
