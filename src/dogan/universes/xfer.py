"""MVP-B: Structural Transfer (`xfer`), version 1.

Latent structure. A hidden Moore machine: S states, A actions, a transition table
delta[s][a] and an output label lambda[s] in {0..L-1}. The machine is *minimal*
(every pair of states is distinguished by some action sequence) and every state is
reachable from the start state 0. These are checked exactly at generation time.

Surfaces. The same machine can be presented in different surface families:
    "tokens"  actions and outputs are random nonsense tokens
    "colors"  actions are compass moves, outputs are colour names
Only the presentation differs; the hidden structure is identical.

Task. Experiments: the system submits an action sequence and observes the output
labels along the run, starting in state 0. Afterwards it gets Q query sequences
and must predict the final output label of each. Success = all queries exact.

Transfer protocol (H3, protocol §3). `sample_triple` returns
    (learn, test_same, test_other)
where `learn` and `test_same` share the hidden machine but use different
surfaces, and `test_other` is a different machine of the same declared features
on the test surface (placebo / control). Learning gain = success(test_same after
learn) - success(test_other after learn), at equal budget.

Declared features (orthogonal sampling, RD-019): S states (size), A actions (size),
Dd distinguishing depth (composition) = number of Moore refinement rounds needed to
separate all states, computed exactly. Impossible cells are rejected: Dd <= S - 2,
and Dd = 0 requires S <= N_LABELS.

Certificate: solvable True (queries are computable from the machine). Upper bound on
experiments for full identification: every sequence of length <= S - 1 + Dd suffices
to reach and separate all states (Moore); reported as n_steps_upper.
p_win_random = L**(-Q) for uniform guessing.
"""

from __future__ import annotations

from itertools import product
from typing import Any

from dogan.core.generator import Generator
from dogan.core.rng import DetRNG
from dogan.core.types import Certificate, Feature, Instance, Outcome

N_LABELS = 3
N_QUERIES = 5
QUERY_LEN = 6
MAX_TRIES = 5_000
SURFACES = ("tokens", "colors")
COMPASS = ["north", "east", "south", "west"]
COLOURS = ["red", "green", "blue", "amber", "violet"]

Machine = tuple[tuple[tuple[int, ...], ...], tuple[int, ...]]  # (delta, lambda)


def outputs(machine: Machine, seq: list[int]) -> list[int]:
    delta, lam = machine
    s, out = 0, []
    for a in seq:
        s = delta[s][a]
        out.append(lam[s])
    return out


def reachable(machine: Machine) -> bool:
    delta, _ = machine
    seen, todo = {0}, [0]
    while todo:
        s = todo.pop()
        for t in delta[s]:
            if t not in seen:
                seen.add(t)
                todo.append(t)
    return len(seen) == len(delta)


def distinguishing_depth(machine: Machine) -> int | None:
    """Rounds of Moore partition refinement until stable; None if not minimal."""
    delta, lam = machine
    n = len(lam)
    cls = list(lam)
    depth = 0
    while True:
        sig = [(cls[s],) + tuple(cls[delta[s][a]] for a in range(len(delta[s]))) for s in range(n)]
        ids = {k: i for i, k in enumerate(sorted(set(sig)))}
        new = [ids[x] for x in sig]
        if len(set(new)) == len(set(cls)):
            return depth if len(set(cls)) == n else None
        cls, depth = new, depth + 1


def _skin(surface: str, a: int, rng: DetRNG) -> tuple[list[str], list[str]]:
    if surface == "colors":
        return rng.sample(COMPASS, a), rng.sample(COLOURS, N_LABELS)
    vowels, cons = "aeiou", "bdfgklmnprstvz"
    def tok() -> str:
        return rng.choice(cons) + rng.choice(vowels) + rng.choice(cons) + rng.choice(vowels)
    acts: list[str] = []
    while len(acts) < a:
        t = tok()
        if t not in acts:
            acts.append(t)
    labs: list[str] = []
    while len(labs) < N_LABELS:
        t = tok().upper()
        if t not in labs:
            labs.append(t)
    return acts, labs


class StructuralTransfer(Generator):
    id = "xfer"
    version = "1"
    n_queries = N_QUERIES
    features = (
        Feature("S", "size", 2, 6),
        Feature("A", "size", 2, 3),
        Feature("Dd", "composition", 0, 5),
    )

    def check_params(self, params: dict[str, int]) -> None:
        super().check_params(params)
        # Mathematically impossible cells (not merely rare): refinement starts from >= 2
        # label classes, so Dd <= S - 2; with N_LABELS labels, Dd = 0 needs S <= N_LABELS.
        if params["Dd"] > max(0, params["S"] - 2):
            raise ValueError("xfer: Dd must be <= S - 2")
        if params["Dd"] == 0 and params["S"] > N_LABELS:
            raise ValueError(f"xfer: Dd = 0 requires S <= {N_LABELS}")

    def _machine(self, rng: DetRNG, s: int, a: int, dd: int) -> Machine:
        for _ in range(MAX_TRIES):
            delta = tuple(tuple(rng.randbelow(s) for _ in range(a)) for _ in range(s))
            lam = tuple(rng.randbelow(N_LABELS) for _ in range(s))
            m: Machine = (delta, lam)
            if reachable(m) and distinguishing_depth(m) == dd:
                return m
        raise ValueError(f"xfer: no minimal machine with S={s} A={a} Dd={dd} in {MAX_TRIES} tries")

    def _instance(self, params: dict[str, int], seed: str, machine: Machine, surface: str,
                  rng: DetRNG) -> Instance:
        a = params["A"]
        acts, labs = _skin(surface, a, rng.derive(f"skin/{surface}"))
        q_rng = rng.derive(f"queries/{surface}")
        queries = [[q_rng.randbelow(a) for _ in range(QUERY_LEN)] for _ in range(self.n_queries)]
        upper = sum(a ** k for k in range(1, params["S"] + params["Dd"] + 1))
        cert = Certificate(solvable=True, method=(
            "xfer-v1: minimal+reachable Moore machine checked exactly; experiments upper "
            "bound = all sequences up to length S-1+Dd+1; uniform-guess p_win"),
            n_steps_upper=upper, p_win_random=float(N_LABELS) ** (-self.n_queries))
        return Instance(
            generator_id=self.id, generator_version=self.version, params=dict(params),
            seed=f"{seed}/{surface}",
            public={"surface": surface, "actions": acts, "labels": labs,
                    "n_queries": self.n_queries, "query_length": QUERY_LEN,
                    "spec": ("A hidden system starts in a fixed initial state. Each action changes "
                             "its state; after each action you observe one label. Run action "
                             "sequences to learn it, then predict the label after each query "
                             "sequence (always starting again from the initial state).")},
            hidden={"delta": [list(r) for r in machine[0]], "lambda": list(machine[1]),
                    "queries": queries,
                    "answers": [labs[outputs(machine, q)[-1]] for q in queries]},
            certificate=cert)

    def sample(self, params: dict[str, int], seed: str, surface: str = "tokens") -> Instance:
        self.check_params(params)
        if surface not in SURFACES:
            raise ValueError(f"xfer: unknown surface {surface!r}")
        s, a, dd = params["S"], params["A"], params["Dd"]
        rng = DetRNG(f"{self.id}/{self.version}/{s},{a},{dd}/{seed}")
        return self._instance(params, seed, self._machine(rng.derive("machine"), s, a, dd),
                              surface, rng)

    def sample_triple(self, params: dict[str, int], seed: str, learn_surface: str = "tokens",
                      test_surface: str = "colors") -> tuple[Instance, Instance, Instance]:
        """(learn, test_same_structure, test_other_structure); see module doc."""
        learn = self.sample(params, seed, learn_surface)
        same = self.sample(params, seed, test_surface)
        other = self.sample(params, seed + "/control", test_surface)
        if other.hidden["delta"] == same.hidden["delta"] and \
                other.hidden["lambda"] == same.hidden["lambda"]:
            raise ValueError("xfer: control machine coincides with the test machine")
        return learn, same, other

    # --- interaction ---

    @staticmethod
    def _machine_of(inst: Instance) -> Machine:
        return (tuple(tuple(r) for r in inst.hidden["delta"]), tuple(inst.hidden["lambda"]))

    def observe(self, inst: Instance, seq: Any) -> list[str] | None:
        acts = inst.public["actions"]
        if (not isinstance(seq, list) or not 1 <= len(seq) <= 2 * QUERY_LEN
                or not all(isinstance(x, str) and x in acts for x in seq)):
            return None
        labs = inst.public["labels"]
        return [labs[o] for o in outputs(self._machine_of(inst), [acts.index(x) for x in seq])]

    @staticmethod
    def queries(inst: Instance) -> list[list[str]]:
        acts = inst.public["actions"]
        return [[acts[i] for i in q] for q in inst.hidden["queries"]]

    def verify(self, instance: Instance, answer: Any) -> Outcome:
        exp = instance.hidden["answers"]
        if not isinstance(answer, list) or len(answer) != len(exp) or \
                not all(isinstance(x, str) for x in answer):
            return Outcome.INVALID_INTERFACE
        return Outcome.SUCCESS if answer == exp else Outcome.FAIL


def all_sequences(a: int, max_len: int) -> list[list[int]]:
    return [list(p) for k in range(1, max_len + 1) for p in product(range(a), repeat=k)]


class StructuralTransferV2(StructuralTransfer):
    """xfer v2: 9 queries so that uniform guessing wins with p = 3**-9 ~ 5.1e-5 <= 1e-4
    (MVP acceptance criterion 7). v1 (5 queries, p ~ 4.1e-3) failed the criterion and is
    kept unchanged only because EXP-009 used it."""

    version = "2"
    n_queries = 9
