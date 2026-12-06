"""EXP-005: first use of the protocol §2 frontier estimator on generated data.

Fits t*_tau along the primary hrd path R (RD-021) for each reference agent and
budget in EXP-003b. Item-level bootstrap is valid because each item has its
own hidden structure (RD-018).

Run:  uv run --with-editable . scripts/exp003b_frontier.py
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from dogan.statistics.frontier import frontier

RES = Path(__file__).resolve().parent.parent / "research" / "experiments" / "results"


def main() -> None:
    wide = "--wide" in sys.argv  # EXP-006 data: R = 1..5, StateSearch ladder L = 1..5
    rows = list(csv.DictReader(open(RES / ("EXP-003-wide.csv" if wide else "EXP-003b.csv"))))
    out = {}
    agents = (("identity",) + tuple(f"state_L{k}" for k in range(1, 6))) if wide else (
        "identity", "search_L1", "search_L2", "search_L3")
    for agent in agents:
        for b in (("4", "8") if wide else ("4", "8", "16")):
            sel = [r for r in rows if r["agent"] == agent and r["budget"] == b]
            x = [float(r["R"]) for r in sel]
            y = [int(r["outcome"] == "success") for r in sel]
            for tau in (0.5, 0.8):
                f = frontier(x, y, tau=tau, boots=500, seed=f"exp005-{agent}-{b}-{tau}",
                             method="bootstrap")  # as published (before RD-031)
                out[f"{agent}|B{b}|tau{tau}"] = {"t_star": round(f.estimate, 2),
                                                 "ci": [round(f.ci_low, 2), round(f.ci_high, 2)],
                                                 "censored": f.censored, "n": f.n}
    name, rng_note = ("EXP-006-frontier.json", "x = R in 1..5; censored to [1,5]") if wide else (
        "EXP-005.json", "x = R in {1,2,3}; estimates censored to [1,3]")
    (RES / name).write_text(json.dumps({"note": rng_note, "fits": out}, indent=1) + "\n")
    for k, v in out.items():
        print(k, v["t_star"], v["ci"], v["censored"] or "")


if __name__ == "__main__":
    main()
