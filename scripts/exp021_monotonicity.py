"""Audit adjacent difficulty levels on existing DOGAN reference runs (C4)."""

from __future__ import annotations

import argparse
import csv
import json
from itertools import pairwise
from pathlib import Path

from scipy.stats import fisher_exact

RESULTS = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"


def path(rows: list[dict[str, str]], feature: str, levels: range, **fixed: str) -> dict:
    selected = [row for row in rows if all(row[key] == value for key, value in fixed.items())]
    cells = []
    for level in levels:
        items = [row for row in selected if int(row[feature]) == level]
        if len(items) != 40:
            raise ValueError(f"{fixed}, {feature}={level}: expected 40 rows, got {len(items)}")
        wins = sum(row["outcome"] == "success" for row in items)
        cells.append({"level": level, "wins": wins, "n": len(items)})
    adjacent = []
    for lower, higher in pairwise(cells):
        a, b = lower["wins"], higher["wins"]
        p = fisher_exact([[a, lower["n"] - a], [b, higher["n"] - b]]).pvalue
        adjacent.append({"from": lower["level"], "to": higher["level"], "win_change": b - a,
                         "fisher_p_two_sided": float(p)})
    return {"feature": feature, "fixed": fixed, "cells": cells, "adjacent": adjacent,
            "observed_nonincreasing": all(item["win_change"] <= 0 for item in adjacent)}


def load(name: str) -> list[dict[str, str]]:
    with (RESULTS / name).open(newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=RESULTS)
    args = parser.parse_args()

    hrd = load("EXP-003-mitm.csv")
    hrd_depth = load("EXP-003.csv")
    isa = load("EXP-013b.csv")
    paths = {"EXP-006b/R": path(hrd, "R", range(1, 6), D="1", agent="mitm_L6", budget="8")}
    for r in (2, 3):
        paths[f"EXP-003/D/R{r}"] = path(hrd_depth, "D", range(1, r + 1),
                                        R=str(r), agent="search", budget="16")
    for probes in (4, 8, 16):
        paths[f"EXP-013b/O/p{probes}"] = path(isa, "O", range(2, 6),
                                              agent=f"infer_p{probes}_fast", budget=str(3 * probes))
    for exp_id in ("EXP-018", "EXP-019"):
        xfer = load(f"{exp_id}.csv")
        for budget in ("16", "32"):
            for dd in (1, 2):
                paths[f"{exp_id}/S/Dd{dd}/B{budget}"] = path(
                    xfer, "S", range(dd + 2, 6), Dd=str(dd), agent="state_merge", budget=budget,
                )
            for s in (4, 5):
                paths[f"{exp_id}/Dd/S{s}/B{budget}"] = path(
                    xfer, "Dd", range(1, 3), S=str(s), agent="state_merge", budget=budget,
                )
    tests = sorted((item for result in paths.values() for item in result["adjacent"]),
                   key=lambda item: item["fisher_p_two_sided"])
    previous = 0.0
    for i, item in enumerate(tests):
        previous = min(1.0, max(previous, (len(tests) - i) * item["fisher_p_two_sided"]))
        item["holm_p"] = previous

    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "EXP-021.json").write_text(json.dumps(paths, indent=2) + "\n")


if __name__ == "__main__":
    main()
