"""Test xfer v2 structural monotonicity on a larger independent sample."""

from __future__ import annotations

import argparse
import csv
import json
from itertools import product
from pathlib import Path

from exp017_xfer_gate import CELLS, stats
from scipy.stats import fisher_exact

from dogan.agents.xfer_reference import StateMergeLearner, run_xfer_episode
from dogan.universes.xfer import StructuralTransferV2

RESULTS = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"
ITEMS = 200
BUDGETS = (16, 32)
CONTRASTS = (("S", (3, 1), (4, 1)), ("S", (4, 1), (5, 1)), ("S", (4, 2), (5, 2)),
             ("Dd", (4, 1), (4, 2)), ("Dd", (5, 1), (5, 2)))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=RESULTS)
    args = parser.parse_args()
    gen = StructuralTransferV2()
    by_cell = {(s, dd, b): [] for (s, dd), b in product(CELLS, BUDGETS)}
    rows = []
    for (s, dd), i in product(CELLS, range(ITEMS)):
        seed = f"exp029-{s}-{dd}-{i}"
        inst = gen.sample({"S": s, "A": 2, "Dd": dd}, seed, "colors")
        for budget in BUDGETS:
            episode = run_xfer_episode(gen, inst, StateMergeLearner(), budget)
            row = {"S": s, "Dd": dd, "seed": seed, "instance_id": inst.instance_id,
                   "budget": budget, "outcome": episode.outcome.value,
                   "queries_correct": episode.queries_correct, "experiments_used": episode.experiments_used}
            by_cell[s, dd, budget].append(row)
            rows.append(row)
    summaries = {key: stats(items) for key, items in by_cell.items()}
    comparisons = []
    for (axis, lower, higher), budget in product(CONTRASTS, BUDGETS):
        a = summaries[(*lower, budget)]["wins"]
        b = summaries[(*higher, budget)]["wins"]
        result = fisher_exact([[a, ITEMS - a], [b, ITEMS - b]])
        comparisons.append({"axis": axis, "lower": lower, "higher": higher, "budget": budget,
                            "lower_wins": a, "higher_wins": b, "difference": (b - a) / ITEMS,
                            "fisher_p_two_sided": float(result.pvalue)})
    corrected = 0.0
    for i, comparison in enumerate(sorted(comparisons, key=lambda x: x["fisher_p_two_sided"])):
        corrected = min(1.0, max(corrected, (len(comparisons) - i) * comparison["fisher_p_two_sided"]))
        comparison["holm_p"] = corrected
    summary = {"cells": {f"S{s}Dd{dd}|B{b}": report for (s, dd, b), report in summaries.items()},
               "comparisons": comparisons}
    args.out_dir.mkdir(parents=True, exist_ok=True)
    with (args.out_dir / "EXP-029.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (args.out_dir / "EXP-029.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
