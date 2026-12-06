"""EXP-006b frontier fits along R for the MITM ladder (profile-likelihood intervals, RD-031).

Run:  uv run --with-editable . scripts/exp006b_frontier.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from dogan.statistics.frontier import frontier

RES = Path(__file__).resolve().parent.parent / "research" / "experiments" / "results"


def main() -> None:
    rows = list(csv.DictReader(open(RES / "EXP-003-mitm.csv")))
    out = {}
    for agent in ("mitm_L2", "mitm_L4", "mitm_L6"):
        for b in ("4", "8"):
            sel = [r for r in rows if r["agent"] == agent and r["budget"] == b]
            for tau in (0.5, 0.8):
                f = frontier([float(r["R"]) for r in sel],
                             [int(r["outcome"] == "success") for r in sel], tau=tau)
                out[f"{agent}|B{b}|tau{tau}"] = {"t_star": round(f.estimate, 2),
                                                 "ci": [round(f.ci_low, 2), round(f.ci_high, 2)],
                                                 "censored": f.censored}
    (RES / "EXP-006b-frontier.json").write_text(json.dumps(
        {"note": "x = R in 1..5 (A=4, V=3, D=1); profile CI; censored to [1,5]", "fits": out},
        indent=1) + "\n")
    for k, v in out.items():
        print(k, v["t_star"], v["ci"], v["censored"] or "")


if __name__ == "__main__":
    main()
