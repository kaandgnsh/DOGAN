"""Separate opcode inference errors from example ambiguity on ISA size paths."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from dogan.agents.isa_reference import InferAndSearch, examples, run_isa_episode
from dogan.core.types import Outcome
from dogan.universes.isa import INPUTS, AlgorithmicDiscoveryV4, Op, apply

RESULTS = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"


class TracedSearch(InferAndSearch):
    inferred: list[Op] | None = None

    def _search(self, ops: list[Op], names: list[str], k: int,
                ex: list[tuple[list[int], int]]) -> list[Any] | None:
        self.inferred = ops
        return super()._search(ops, names, k, ex)

    def with_exact_semantics(self, ops: list[Op], names: list[str], k: int,
                             shown: list[list[tuple[list[int], int]]]) -> list[list[Any]]:
        candidates = [self._search_np(ops, names, k, target) for target in shown]
        if any(program is None for program in candidates):
            raise ValueError("exact semantics could not recover an example-consistent program")
        return [program for program in candidates if program is not None]


def diagnose(source: dict[str, str], gen: AlgorithmicDiscoveryV4) -> dict:
    seed = source["seed"]
    params = {k: int(v) for k, v in (part.split("=") for part in source["params"].split(","))}
    inst = gen.sample(params, seed)
    if inst.instance_id != source["instance_id"]:
        raise ValueError(f"{seed}: wrong archived instance id")
    agent = TracedSearch(seed, probes=24, max_len=2, max_states=1_500_000, fast=True)
    episode = run_isa_episode(gen, inst, agent, int(source["budget"]))
    if episode.outcome != source["outcome"] or episode.experiments_used != int(source["experiments_used"]):
        raise ValueError(f"{seed}: reference outcome or budget differs from archive")
    if agent.inferred is None:
        raise ValueError(f"{seed}: reference did not record any inferred opcodes")

    true_ops = [tuple(op) for op in inst.hidden["ops"]]
    mismatched = sum(any(apply(wanted, x, y) != apply(found, x, y) for x, y in INPUTS)
                     for wanted, found in zip(true_ops, agent.inferred, strict=True))
    shown = examples(inst)
    exact = agent.with_exact_semantics(true_ops, inst.public["opcodes"], params["K"], shown)
    exact_outcome = gen.verify(inst, exact)
    if exact_outcome is Outcome.INVALID_INTERFACE or (mismatched == 0 and exact_outcome != episode.outcome):
        raise ValueError(f"{seed}: inconsistent exact-semantics probe")
    for target_examples, program in zip(shown, exact, strict=True):
        for x, expected in target_examples:
            outputs = gen.run_program(inst, program, x)
            if outputs is None or outputs[0] != expected:
                raise ValueError(f"{seed}: exact-semantics submission misses a displayed example")
    return {**source, "mismatched_opcodes": mismatched, "exact_semantics_outcome": exact_outcome.value,
            "counterexample_outside_displayed": exact_outcome is Outcome.FAIL}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=RESULTS)
    args = parser.parse_args()
    gen = AlgorithmicDiscoveryV4()
    rows = []
    counts = defaultdict(Counter)
    for experiment in ("EXP-030", "EXP-031"):
        with (RESULTS / f"{experiment}.csv").open(newline="") as source:
            for row in csv.DictReader(source):
                if row["family"] != "isa":
                    continue
                record = diagnose(row, gen)
                rows.append({"source": experiment, **record})
                cell = counts[f"{experiment}|{row['params']}|B{row['budget']}"]
                cell["n"] += 1
                cell["mismatched_semantics"] += bool(record["mismatched_opcodes"])
                cell[f"{record['outcome']}→{record['exact_semantics_outcome']}"] += 1
    args.out_dir.mkdir(parents=True, exist_ok=True)
    with (args.out_dir / "EXP-033.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (args.out_dir / "EXP-033.json").write_text(json.dumps(counts, indent=2) + "\n")


if __name__ == "__main__":
    main()
