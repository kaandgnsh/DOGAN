"""Check ISA v4 oracle solutions and adversarial candidates for H9(a)."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from dogan.agents.isa_reference import examples
from dogan.core.types import Instance, Outcome
from dogan.universes.isa import INPUTS, AlgorithmicDiscoveryV4, execute

OUT = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=OUT)
    out_dir = parser.parse_args().out_dir
    gen = AlgorithmicDiscoveryV4()
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    discrepancies = []
    equivalent_mutations = 0
    for optimum, i in product((2, 3), range(10)):
        seed = f"exp020-o{optimum}-{i}"
        inst = gen.sample({"K": 3, "N": 3, "O": optimum}, seed)
        names = inst.public["opcodes"]
        k = inst.public["registers"]
        limit = inst.public["max_program_length"]
        ops = [tuple(op) for op in inst.hidden["ops"]]
        planted = [[tuple(ins) for ins in prog] for prog in inst.hidden["planted_all"]]
        targets = inst.hidden["targets"]
        inst_examples = examples(inst)
        good = [[[names[o], d, s] for o, d, s in prog] for prog in planted]

        def check(group: str, candidate: list, expected: Outcome, instance: Instance = inst) -> None:
            actual = gen.verify(instance, candidate)
            counts[group][actual.value] += 1
            if actual != expected:
                discrepancies.append({"seed": instance.seed, "group": group, "candidate": candidate,
                                      "expected": expected.value, "actual": actual.value})

        check("planted", good, Outcome.SUCCESS)
        check("swapped_targets", good[::-1], Outcome.FAIL)
        check("only_first_correct", [good[0], good[0]], Outcome.FAIL)
        check("only_second_correct", [good[1], good[1]], Outcome.FAIL)
        check("empty_programs", [[], []], Outcome.FAIL)
        for candidate in (good[:1], [[["?", 0, 0]], good[1]], [[[names[0], -1, 0]], good[1]],
                          [[[names[0], 0, k]], good[1]], [[[names[0], 0, True]], good[1]],
                          [[[names[0], 0, 0.0]], good[1]],
                          [[[names[0], 0, 0]] * (limit + 1), good[1]]):
            check("malformed", candidate, Outcome.INVALID_INTERFACE)

        for target_id, prog in enumerate(planted):
            shown = {tuple(x) for x, _ in inst_examples[target_id]}
            for pos, op, dst, src in product(range(len(prog)), range(len(names)), range(k), range(k)):
                variant = (op, dst, src)
                if variant == prog[pos]:
                    continue
                changed = [*prog[:pos], variant, *prog[pos + 1:]]
                mismatches = {x for x, y in zip(INPUTS, targets[target_id], strict=True)
                              if execute(ops, changed, x, k)[0] != y}
                if not mismatches:
                    equivalent_mutations += 1
                    continue
                candidate = good.copy()
                candidate[target_id] = [[names[o], d, s] for o, d, s in changed]
                group = "agrees_with_examples" if mismatches.isdisjoint(shown) else "semantic_mutation"
                check(group, candidate, Outcome.FAIL)

    result = {"items": 20, "input_domain_size": len(INPUTS), "counts": counts,
              "equivalent_mutations_excluded": equivalent_mutations, "discrepancies": discrepancies}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "EXP-020.json").write_text(json.dumps(result, indent=2) + "\n")
    if discrepancies:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
