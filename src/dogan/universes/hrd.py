"""MVP-A: Hidden Rule Discovery (`hrd`), version 1.

World. A hidden program F maps an input vector x in {0..V-1}^A to an output
vector. F applies R conditional-increment rules in order:

    rule (c, v, t, k):  if x[c] == v then x[t] := (x[t] + k) mod V,   t != c

Rules read the *current* vector, so an earlier rule can enable or disable a
later one. Rule j depends on an earlier rule i iff t_i == c_j. The
**composition depth** D is the length of the longest dependency chain.

Interaction. The system may run experiments (choose x, observe F(x)) within
its budget. Afterwards it receives Q query inputs it has not been shown and
must predict F on all of them. Success = every query output exact.

Declared features (sampled orthogonally, RD-019; constraint D <= R):
    A attributes (size), V values (size), R rules (size), D depth (composition).

v1 discloses the rule grammar to the system (a stated scientific prior).
Hiding the grammar is a separate generator (held-out-generator split), not
a parameter of this one.

Certificate (only what is exactly known):
    solvable       True: F is total and every query is computable.
    n_steps_upper  V**A: exhaustive experimentation identifies F on all inputs.
    n_steps_lower  None: the exact minimum needs hypothesis elimination over
                   the grammar, intractable for large R (OQ-11).
    p_win_random   V**(-A*Q): the uniform-guess policy with no experiments.
No subset of rules is removable without changing F, and D is exact.
These are enforced by rejection sampling, so declared features never
overstate the real structure.
"""

from __future__ import annotations

from collections.abc import Callable
from itertools import product
from typing import Any

from dogan.core.generator import Generator
from dogan.core.rng import DetRNG
from dogan.core.types import Certificate, Feature, Instance, Outcome

Rule = tuple[int, int, int, int]  # (cond_attr, cond_val, target_attr, increment)

N_QUERIES = 5
MAX_TRIES = 20_000

GRAMMAR = (
    "Hidden program: an ordered list of rules (c, v, t, k). For each rule in order: "
    "if x[c] == v then x[t] = (x[t] + k) mod V, with t != c and 1 <= k < V. "
    "Rules see the vector as modified by earlier rules. Output is the final vector."
)


def run(rules: list[Rule], x: tuple[int, ...], v_mod: int) -> tuple[int, ...]:
    y = list(x)
    for c, v, t, k in rules:
        if y[c] == v:
            y[t] = (y[t] + k) % v_mod
    return tuple(y)


GRAMMAR_SET = (
    "Hidden program: an ordered list of rules (c, v, t, k). For each rule in order: "
    "if x[c] == v then x[t] = k, with t != c and 0 <= k < V. "
    "Rules see the vector as modified by earlier rules. Output is the final vector."
)


def run_set(rules: list[Rule], x: tuple[int, ...], v_mod: int) -> tuple[int, ...]:
    """Grammar "set": a firing rule overwrites x[t] with the constant k."""
    y = list(x)
    for c, v, t, k in rules:
        if y[c] == v:
            y[t] = k
    return tuple(y)


Runner = Callable[[list[Rule], tuple[int, ...], int], tuple[int, ...]]
RUNNERS: dict[str, Runner] = {"inc": run, "set": run_set}
K_RANGE: dict[str, Callable[[int], range]] = {"inc": lambda v: range(1, v),
                                              "set": lambda v: range(0, v)}


def grammar_of(public: dict[str, Any]) -> str:
    """Instances without a grammar_id (hrd v1) use the increment grammar."""
    return str(public.get("grammar_id", "inc"))


def depth(rules: list[Rule]) -> int:
    """Longest chain i1 < i2 < ... with t_{i_m} == c_{i_{m+1}} (a single rule has depth 1)."""
    best = [1] * len(rules)
    for j, (cj, _, _, _) in enumerate(rules):
        for i in range(j):
            if rules[i][2] == cj:
                best[j] = max(best[j], best[i] + 1)
    return max(best, default=0)


def _table(rules: list[Rule], a: int, v_mod: int, runner: Runner = run
           ) -> tuple[tuple[int, ...], ...]:
    return tuple(runner(rules, x, v_mod) for x in product(range(v_mod), repeat=a))


def all_live(rules: list[Rule], a: int, v_mod: int, runner: Runner = run) -> bool:
    """No non-empty subset of rules can be removed without changing F.

    Single-rule liveness is not enough: with V=2, two identical increments cancel,
    so the program is the identity although each rule alone looks live.
    """
    full = _table(rules, a, v_mod, runner)
    n = len(rules)
    for mask in range(1, 1 << n):
        kept = [rules[i] for i in range(n) if not mask >> i & 1]
        if _table(kept, a, v_mod, runner) == full:
            return False
    return True


class HiddenRuleDiscovery(Generator):
    id = "hrd"
    version = "1"
    grammar_id = "inc"
    _method = ("hrd-v1: exhaustive upper bound; liveness+depth by construction; "
               "uniform-guess p_win")
    features = (
        Feature("A", "size", 2, 6),
        Feature("V", "size", 2, 4),
        Feature("R", "size", 1, 6),
        Feature("D", "composition", 1, 6),
    )

    def check_params(self, params: dict[str, int]) -> None:
        super().check_params(params)
        if params["D"] > params["R"]:
            raise ValueError("hrd: D must be <= R")

    def _sample_k(self, rng: DetRNG, v_mod: int) -> int:
        return rng.randint(1, v_mod - 1)

    def _public(self, a: int, v_mod: int, n_queries: int) -> dict[str, Any]:
        return {"A": a, "V": v_mod, "grammar": GRAMMAR, "n_queries": n_queries}

    def _sample_rules(self, rng: DetRNG, a: int, v_mod: int, r: int, d: int) -> list[Rule]:
        for _ in range(MAX_TRIES):
            rules: list[Rule] = []
            for _ in range(r):
                c = rng.randbelow(a)
                t = rng.choice([i for i in range(a) if i != c])
                rules.append((c, rng.randbelow(v_mod), t, self._sample_k(rng, v_mod)))
            if depth(rules) == d and all_live(rules, a, v_mod, RUNNERS[self.grammar_id]):
                return rules
        raise ValueError(f"hrd: no live program with A={a} V={v_mod} R={r} D={d} "
                         f"found in {MAX_TRIES} tries (treat as infeasible cell)")

    def sample(self, params: dict[str, int], seed: str) -> Instance:
        self.check_params(params)
        a, v_mod, r, d = params["A"], params["V"], params["R"], params["D"]
        rng = DetRNG(f"{self.id}/{self.version}/{a},{v_mod},{r},{d}/{seed}")
        rules = self._sample_rules(rng.derive("rules"), a, v_mod, r, d)
        space = list(product(range(v_mod), repeat=a))
        q_rng = rng.derive("queries")
        queries = q_rng.sample(space, min(N_QUERIES, len(space)))
        cert = Certificate(
            solvable=True,
            method=self._method,
            n_steps_upper=v_mod ** a,
            p_win_random=float(v_mod) ** (-a * len(queries)),
        )
        return Instance(
            generator_id=self.id, generator_version=self.version, params=dict(params), seed=seed,
            public=self._public(a, v_mod, len(queries)),
            hidden={"rules": [list(x) for x in rules],
                    "queries": [list(q) for q in queries],
                    "answers": [list(RUNNERS[self.grammar_id](rules, q, v_mod))
                                for q in queries]},
            certificate=cert,
        )

    # --- interaction, used by the harness; reads hidden state, never exposes it ---

    @staticmethod
    def _rules(instance: Instance) -> list[Rule]:
        return [(c, v, t, k) for c, v, t, k in instance.hidden["rules"]]

    def observe(self, instance: Instance, x: Any) -> tuple[int, ...] | None:
        """One experiment. Returns None for a malformed input (counted, not executed)."""
        a, v_mod = instance.public["A"], instance.public["V"]
        if (not isinstance(x, (list, tuple)) or len(x) != a
                or not all(isinstance(e, int) and not isinstance(e, bool) and 0 <= e < v_mod
                           for e in x)):
            return None
        return RUNNERS[grammar_of(instance.public)](self._rules(instance), tuple(x), v_mod)

    @staticmethod
    def queries(instance: Instance) -> list[list[int]]:
        """Revealed to the system only after its experiment phase ends."""
        return [list(q) for q in instance.hidden["queries"]]

    def verify(self, instance: Instance, answer: Any) -> Outcome:
        expected = instance.hidden["answers"]
        if (not isinstance(answer, (list, tuple)) or len(answer) != len(expected)
                or not all(isinstance(row, (list, tuple)) and len(row) == instance.public["A"]
                           and all(isinstance(e, int) and not isinstance(e, bool) for e in row)
                           for row in answer)):
            return Outcome.INVALID_INTERFACE
        return Outcome.SUCCESS if [list(r) for r in answer] == expected else Outcome.FAIL


class HiddenRuleDiscoverySet(HiddenRuleDiscovery):
    """Generator-level holdout variant of hrd: same interface, a different rule grammar.

    A firing rule *sets* x[t] := k instead of incrementing it. Systems that learned the
    increment grammar meet a structurally new rule family here (the "generator" level of
    the generalisation hierarchy, protocol §3). The grammar is disclosed in `public` and
    tagged by `grammar_id`, so information-matched references can adapt.
    """

    id = "hrd-set"
    version = "1"
    grammar_id = "set"
    _method = ("hrd-set-v1: exhaustive upper bound; liveness+depth by construction; "
               "uniform-guess p_win")

    def _sample_k(self, rng: DetRNG, v_mod: int) -> int:
        return rng.randbelow(v_mod)

    def _public(self, a: int, v_mod: int, n_queries: int) -> dict[str, Any]:
        return {"A": a, "V": v_mod, "grammar": GRAMMAR_SET, "grammar_id": "set",
                "n_queries": n_queries}
