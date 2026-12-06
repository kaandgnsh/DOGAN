"""EXP-013 frontier fits along the certified optimum O (isa v4, fast references; profile CI).

Run:  uv run --with-editable . scripts/exp013_frontier.py
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from dogan.statistics.frontier import frontier

RES = Path(__file__).resolve().parent.parent / "research" / "experiments" / "results"


def main() -> None:
    b = "--b" in sys.argv  # EXP-013b: 40 items/O, probes 4/8/16
    name = "EXP-013b" if b else "EXP-013"
    rows = list(csv.DictReader(open(RES / f"{name}.csv")))
    out = {}
    for agent in (("infer_p4_fast", "infer_p8_fast", "infer_p16_fast") if b
                  else ("infer_p4_fast", "infer_p8_fast")):
        sel = [r for r in rows if r["agent"] == agent]
        for tau in (0.5, 0.8):
            f = frontier([float(r["O"]) for r in sel],
                         [int(r["outcome"] == "success") for r in sel], tau=tau)
            out[f"{agent}|tau{tau}"] = {"t_star": round(f.estimate, 2),
                                        "ci": [round(f.ci_low, 2), round(f.ci_high, 2)],
                                        "censored": f.censored}
    with open(RES / f"{name}-frontier.json", "w") as fh:
        json.dump({"note": "isa v4, x = certified optimum O in 2..5; profile CI; censored",
                   "fits": out}, fh, indent=1)


if __name__ == "__main__":
    main()
