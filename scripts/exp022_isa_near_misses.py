"""Use example-consistent reference programs to audit full-domain ISA verification."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from functools import partial
from pathlib import Path

from dogan.agents.isa_reference import InferAndSearch, examples
from dogan.core.types import Outcome
from dogan.universes.isa import INPUTS, AlgorithmicDiscoveryV4

RESULTS = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=RESULTS)
    args = parser.parse_args()
    gen = AlgorithmicDiscoveryV4()
    counts: Counter[str] = Counter()
    witnesses = []
    for i in range(30):
        seed = f"exp022-{i}"
        inst = gen.sample({"K": 3, "N": 3, "O": 3}, seed)
        names = inst.public["opcodes"]
        shown = examples(inst)
        good = [[[names[o], d, s] for o, d, s in prog] for prog in inst.hidden["planted_all"]]

        observe = partial(gen.run_program, inst)
        agent = InferAndSearch(seed, probes=16, max_len=5, max_states=1_500_000, fast=True)
        candidates = agent.solve(inst.public, shown, 48, observe)
        if candidates is None:
            counts["missing_program"] += len(good)
            continue
        for target_id, (program, target, sample) in enumerate(zip(
            candidates, inst.hidden["targets"], shown, strict=True,
        )):
            if program is None:
                counts["missing_program"] += 1
                continue
            values = [observe(program, list(x)) for x in INPUTS]
            if any(value is None for value in values):
                counts["invalid_program"] += 1
                continue
            outputs = {x: value[0] for x, value in zip(INPUTS, values, strict=True) if value is not None}
            if any(outputs[tuple(x)] != expected for x, expected in sample):
                counts["displayed_example_mismatch"] += 1
                continue
            witness = next(((x, y) for x, y in zip(INPUTS, target, strict=True) if outputs[x] != y), None)
            if witness is None:
                counts["fully_correct"] += 1
                continue
            x, expected = witness
            pair = good.copy()
            pair[target_id] = program
            actual = gen.verify(inst, pair)
            counts["near_miss_rejected" if actual is Outcome.FAIL else "unexpected_outcome"] += 1
            witnesses.append({"seed": seed, "target": target_id, "program": program, "input": x,
                              "expected": expected, "output": outputs[x], "outcome": actual.value})

    result = {"items": 30, "candidates": dict(sorted(counts.items())), "witnesses": witnesses}
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "EXP-022.json").write_text(json.dumps(result, indent=2) + "\n")
    if not witnesses or counts["unexpected_outcome"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
