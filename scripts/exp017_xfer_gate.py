"""EXP-017: xfer v2 from-scratch reference gate on matched development items."""

from __future__ import annotations

import csv
import json
from argparse import ArgumentParser
from pathlib import Path

from scipy.stats import binomtest

from dogan.agents.xfer_reference import (
    MajorityLabel,
    StateMergeLearner,
    TableLearner,
    run_xfer_episode,
)
from dogan.core.rng import DetRNG
from dogan.core.types import Outcome
from dogan.universes.xfer import StructuralTransferV2

OUT = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"
CELLS = ((3, 1), (4, 1), (4, 2), (5, 1), (5, 2))
BUDGETS = (4, 8, 16, 32)
ITEMS = 40


class UniformGuess:
    name = "uniform"

    def __init__(self, seed: str) -> None:
        self.rng = DetRNG(f"exp017/uniform/{seed}")

    def solve(self, public, budget, observe, get_queries):
        return [self.rng.choice(public["labels"]) for _ in get_queries()]


def stats(rows: list[dict]) -> dict:
    wins = sum(row["outcome"] == Outcome.SUCCESS for row in rows)
    ci = binomtest(wins, len(rows)).proportion_ci(method="exact")
    return {"wins": wins, "n": len(rows), "ci95_exact": [float(ci.low), float(ci.high)],
            "mean_queries_correct": sum(row["queries_correct"] for row in rows) / len(rows)}


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=OUT)
    runs = parser.add_mutually_exclusive_group()
    runs.add_argument("--state-merge", action="store_true", help="run EXP-018 on the same items")
    runs.add_argument("--replicate", action="store_true", help="run EXP-019 on independent items")
    args = parser.parse_args()
    out_dir = args.out_dir
    learner = StateMergeLearner if args.state_merge or args.replicate else TableLearner
    exp_id = "EXP-017"
    seed_prefix = "exp017"
    if args.state_merge:
        exp_id = "EXP-018"
    if args.replicate:
        exp_id, seed_prefix = "EXP-019", "exp019"
    gen = StructuralTransferV2()
    rows = []
    summary = {}
    for s, dd in CELLS:
        by_budget = {budget: {name: [] for name in ("uniform", "majority", learner.name)}
                     for budget in BUDGETS}
        for i in range(ITEMS):
            seed = f"{seed_prefix}-{s}-{dd}-{i}"
            inst = gen.sample({"S": s, "A": 2, "Dd": dd}, seed, "colors")
            for budget in BUDGETS:
                agents = (UniformGuess(seed), MajorityLabel(seed), learner())
                for agent in agents:
                    episode = run_xfer_episode(gen, inst, agent, budget)
                    row = dict(S=s, Dd=dd, seed=seed, instance_id=inst.instance_id,
                               agent=episode.agent, budget=budget, outcome=episode.outcome.value,
                               experiments_used=episode.experiments_used,
                               queries_correct=episode.queries_correct)
                    rows.append(row)
                    by_budget[budget][agent.name].append(row)

        ladder = {budget: stats(by_budget[budget][learner.name]) for budget in BUDGETS}
        for budget in BUDGETS:
            uniform = stats(by_budget[budget]["uniform"])
            majority = stats(by_budget[budget]["majority"])
            strongest = ladder[budget]
            ladder_wins = [ladder[cap]["wins"] for cap in BUDGETS if cap <= budget]
            separated = uniform["ci95_exact"][1] < strongest["ci95_exact"][0]
            monotone = ladder_wins == sorted(ladder_wins)
            summary[f"S{s}Dd{dd}|B{budget}"] = {
                "uniform": uniform, "majority": majority, learner.name: strongest,
                f"{learner.name}_ladder_wins": ladder_wins, "separated_from_uniform": separated,
                "monotone_ladder": monotone, "gate_passed": separated and monotone,
            }

    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / f"{exp_id}.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (out_dir / f"{exp_id}.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
