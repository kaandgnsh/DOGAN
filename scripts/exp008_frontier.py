"""EXP-008 frontier fits along the certified optimum O (isa v2 references).

Reproduces results/EXP-008-frontier.json exactly (percentile bootstrap, as published
before RD-031). Run:  uv run --with-editable . scripts/exp008_frontier.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from dogan.statistics.frontier import frontier

RES = Path(__file__).resolve().parent.parent / "research" / "experiments" / "results"


def main() -> None:
    rows = list(csv.DictReader(open(RES / "EXP-008.csv")))
    out = {}
    for agent in ("infer_p4", "infer_p8"):
        sel = [r for r in rows if r["agent"] == agent]
        for tau in (0.5, 0.8):
            f = frontier([float(r["O"]) for r in sel], [int(r["outcome"] == "success") for r in sel],
                         tau=tau, boots=500, seed=f"exp008-{agent}-{tau}", method="bootstrap")
            out[f"{agent}|tau{tau}"] = {"t_star": round(f.estimate, 2),
                                        "ci": [round(f.ci_low, 2), round(f.ci_high, 2)],
                                        "censored": f.censored}
    with open(RES / "EXP-008-frontier.json", "w") as fh:
        json.dump({"note": "x = certified optimum O in {2,3,4}; censored to [2,4]", "fits": out},
                  fh, indent=1)


if __name__ == "__main__":
    main()
