"""MVP acceptance criteria (MVP_SCOPE) as executable checks, per family.

  C1 determinism            same (version, params, seed) -> identical content hash
  C2 certificate present    every sampled item has a Certificate with solvable=True
  C5 verifier soundness     the reference answer passes; a perturbed answer fails;
                            a malformed answer is INVALID_INTERFACE
  C7 negative control       p_win_random <= 1e-4 (certified, or a Monte-Carlo
                            upper 95% bound where no closed form exists)
  C8 generator distinctness not applicable until held-out generator variants exist

Run:  uv run --with-editable . scripts/acceptance_checks.py
"""

from __future__ import annotations

import json
import math
import sys
from typing import Any

from dogan.agents.isa_reference import RandomProgram, run_isa_episode
from dogan.core.types import Outcome
from dogan.universes.hrd import HiddenRuleDiscovery
from dogan.universes.isa import AlgorithmicDiscoveryV3, random_program_win_probability
from dogan.universes.xfer import StructuralTransferV2

THRESHOLD = 1e-4
# The lowest NON-tutorial cell of each family is checked. Tutorial cells (exempt from C7
# by MVP_SCOPE): isa O <= 3. Random programs hit O = 2 targets 7/3000 and O = 3 targets
# with bound ~1.2e-3 (K3 N3) / 1.3e-4 (K3 N6); O = 4 passes (7.7e-5). See EXP-010.
CASES: list[tuple[Any, dict[str, int]]] = [
    (HiddenRuleDiscovery(), {"A": 3, "V": 3, "R": 2, "D": 1}),
    (AlgorithmicDiscoveryV3(), {"K": 3, "N": 3, "O": 4}),
    (StructuralTransferV2(), {"S": 4, "A": 2, "Dd": 1}),
]


def reference_answer(gen: Any, inst: Any) -> Any:
    if gen.id == "isa":
        names = inst.public["opcodes"]
        progs = [[[names[o], d, s] for o, d, s in p]
                 for p in inst.hidden.get("planted_all", [inst.hidden["planted"]])]
        return progs if "planted_all" in inst.hidden else progs[0]
    return [list(a) if isinstance(a, list) else a for a in inst.hidden["answers"]]


def perturb(gen: Any, inst: Any, ans: Any) -> Any:
    if gen.id == "isa":
        if "planted_all" in inst.hidden:
            return ans[::-1]  # programs swapped between the two distinct targets
        return []  # empty program cannot equal a non-projection target
    bad = [list(a) if isinstance(a, list) else a for a in ans]
    if gen.id == "hrd":
        bad[0][0] = (bad[0][0] + 1) % inst.public["V"]
    else:
        bad[0] = next(lab for lab in inst.public["labels"] if lab != bad[0])
    return bad


def isa_p_win_bound(gen: Any, params: dict[str, int], items: int = 5, n: int = 40_000
                    ) -> tuple[float, str]:
    """Upper bound on P(win) of the uniform random-program policy (length 1..5).

    Lengths 1-3: exact counts (state-merging DP). Lengths 4-5: Monte-Carlo with a
    one-sided 95% Clopper-Pearson upper bound per length. Worst item is reported.
    """
    from scipy.stats import beta

    from dogan.core.rng import DetRNG
    from dogan.universes.isa import INPUTS, execute

    def one_target(ops: list[Any], k: int, target: tuple[int, ...], key: str
                   ) -> tuple[float, list[int]]:
        exact3 = random_program_win_probability(ops, k, target, 3)
        if exact3 is None:
            return 1.0, []
        bound = exact3 * 3 / 5
        instrs = [(o, d, s) for o in range(len(ops)) for d in range(k) for s in range(k)]
        rng = DetRNG(f"c7-mc/{key}")
        mc = []
        for length in (4, 5):
            wins = 0
            for _ in range(n):
                prog = [rng.choice(instrs) for _ in range(length)]
                wins += tuple(execute(ops, prog, x, k)[0] for x in INPUTS) == target
            bound += (float(beta.ppf(0.95, wins + 1, n - wins)) if wins < n else 1.0) / 5
            mc.append(wins)
        return bound, mc

    worst, detail = 0.0, ""
    for j in range(items):
        it = gen.sample(params, f"c7-{j}")
        ops = [tuple(o) for o in it.hidden["ops"]]
        k = it.public["registers"]
        targets = it.hidden.get("targets", [it.hidden["target"]])
        # random programs for different targets are drawn independently -> product
        bound, mcs = 1.0, []
        for ti, t in enumerate(targets):
            b, mc = one_target(ops, k, tuple(t), f"{it.instance_id}/{ti}")
            bound *= b
            mcs.append(mc)
        if bound > worst:
            worst, detail = bound, f"{len(targets)} target(s), MC wins at L=4,5 per target {mcs}"
    return worst, (f"upper bound, worst of {items} items (exact L<=3 + MC L=4,5, n={n}): "
                   f"{detail}")


def p_win(gen: Any, params: dict[str, int], n: int = 3000) -> tuple[float, str]:
    inst = gen.sample(params, "c7")
    if inst.certificate.p_win_random is not None:
        return inst.certificate.p_win_random, "certified"
    if gen.id == "isa":
        return isa_p_win_bound(gen, params)
    wins = 0
    pool = [gen.sample(params, f"c7-{j}") for j in range(50)]
    for i in range(n):  # isa: random programs, Monte-Carlo with a rule-of-three-style bound
        it = pool[i % len(pool)]
        wins += run_isa_episode(gen, it, RandomProgram(f"c7-{i}"), 0).outcome is Outcome.SUCCESS
    upper = 3.0 / n if wins == 0 else min(1.0, (wins + 1.96 * math.sqrt(wins)) / n)
    return upper, f"Monte-Carlo upper bound ({wins}/{n} random wins)"


def main() -> int:
    report = {}
    ok_all = True
    for gen, params in CASES:
        a, b = gen.sample(params, "c1"), gen.sample(params, "c1")
        insts = [gen.sample(params, f"c2-{i}") for i in range(20)]
        c5 = all(gen.verify(i, reference_answer(gen, i)) is Outcome.SUCCESS
                 and gen.verify(i, perturb(gen, i, reference_answer(gen, i))) is Outcome.FAIL
                 and gen.verify(i, "malformed") is Outcome.INVALID_INTERFACE for i in insts)
        pw, how = p_win(gen, params)
        row = {"C1_determinism": a.content_hash() == b.content_hash(),
               "C2_certificate": all(i.certificate.solvable for i in insts),
               "C5_verifier": c5,
               "C7_p_win_random": pw, "C7_method": how, "C7_pass": pw <= THRESHOLD,
               "C8": "not applicable (no held-out generator variants yet)"}
        ok_all &= all(row[k] for k in ("C1_determinism", "C2_certificate", "C5_verifier",
                                        "C7_pass"))
        report[f"{gen.id} v{gen.version} {params}"] = row
    print(json.dumps(report, indent=1))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
