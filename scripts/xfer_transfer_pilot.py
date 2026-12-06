"""EXP-009: H3 machinery check on xfer v1 with reference agents (no LLMs).

All three conditions are evaluated on the SAME test instance (colors surface), so
item difficulty cannot confound the contrast:
  scratch   TableLearner, no prior                                  (no experience)
  matched   TransferLearner, prior learned on the same machine (tokens surface)
  placebo   TransferLearner, prior learned on an unrelated machine of equal features
Learning gain = rate(matched) - rate(placebo). Transfer cost = rate(scratch) - rate(placebo)
(negative transfer from carrying a wrong prior: probing budget spent on mappings).
Run:  uv run --with-editable . scripts/xfer_transfer_pilot.py
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

from dogan.agents.xfer_reference import TableLearner, TransferLearner, run_xfer_episode
from dogan.universes.xfer import StructuralTransfer

OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "results"
CELLS = [(3, 1), (4, 1), (4, 2), (5, 1), (5, 2)]
BUDGETS = (2, 4, 8, 16)
ITEMS = 40


def wilson(k: int, n: int) -> list[float]:
    z = 1.96
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]


def main() -> None:
    gen = StructuralTransfer()
    rows = []
    for s, dd in CELLS:
        for i in range(ITEMS):
            learn, same, other = gen.sample_triple({"S": s, "A": 2, "Dd": dd},
                                                   f"exp009-{s}-{dd}-{i}")
            prior, placebo = TableLearner(), TableLearner()
            run_xfer_episode(gen, learn, prior, 256)
            run_xfer_episode(gen, other, placebo, 256)  # unrelated machine, same features
            assert prior.model is not None and placebo.model is not None
            for b in BUDGETS:
                for cond, inst, agent in (
                        ("scratch", same, TableLearner()),
                        ("matched", same, TransferLearner(prior.model, f"{i}")),
                        ("placebo", same, TransferLearner(placebo.model, f"{i}"))):
                    r = run_xfer_episode(gen, inst, agent, b)
                    rows.append({"S": s, "Dd": dd, "item": i, "budget": b, "condition": cond,
                                 "outcome": r.outcome.value, "queries_correct": r.queries_correct,
                                 "mapping_found": getattr(agent, "mapping_found", None)})
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "EXP-009.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    summary = {}
    for s, dd in CELLS:
        for b in BUDGETS:
            cell = {}
            for cond in ("scratch", "matched", "placebo"):
                sel = [r for r in rows if (r["S"], r["Dd"], r["budget"], r["condition"]) ==
                       (s, dd, b, cond)]
                k = sum(r["outcome"] == "success" for r in sel)
                cell[cond] = {"success": k, "n": len(sel), "ci95": wilson(k, len(sel))}
            m, pl = cell["matched"]["success"], cell["placebo"]["success"]
            cell["gain"] = round((m - pl) / ITEMS, 3)
            cell["transfer_cost"] = round(
                (cell["scratch"]["success"] - cell["placebo"]["success"]) / ITEMS, 3)
            summary[f"S{s}Dd{dd}|B{b}"] = cell
    (OUT / "EXP-009.json").write_text(json.dumps(summary, indent=1) + "\n")
    for k, v in summary.items():
        print(k, *(f'{c}={v[c]["success"]}/{v[c]["n"]}' for c in ("scratch", "matched", "placebo")),
              "gain", v["gain"], "cost", v["transfer_cost"])


if __name__ == "__main__":
    main()
