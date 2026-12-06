"""Reference agents for `hrd` (protocol §4). They see only what a tested system sees.

Each agent gets the public instance description, an `experiment` callable that
enforces the budget, and then the queries. None of them reads `instance.hidden`.

- RandomAgent       random experiments; answers seen queries from memory, guesses the rest.
- IdentityHeuristic random experiments; answers seen queries from memory, predicts
                    "no change" (x unchanged) for the rest.
- ProgramSearch     enumerates programs of the disclosed grammar by increasing length,
                    keeps those consistent with all observations, answers by majority
                    vote of the consistent programs found. `max_programs` truncates the
                    search (compute budget), which is what makes budget-truncated
                    variants for calibration possible (M02 review RV-1).
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Iterator
from itertools import product
from typing import Any

from dogan.core.rng import DetRNG
from dogan.universes.hrd import K_RANGE, RUNNERS, Rule, grammar_of, run

Vec = tuple[int, ...]
Experiment = Callable[[list[int]], Vec | None]


def _random_experiments(rng: DetRNG, a: int, v: int, budget: int,
                        experiment: Experiment) -> dict[Vec, Vec]:
    space = list(product(range(v), repeat=a))
    seen: dict[Vec, Vec] = {}
    for x in rng.sample(space, min(budget, len(space))):
        y = experiment(list(x))
        if y is not None:
            seen[x] = y
    return seen


class RandomAgent:
    name = "random"

    def __init__(self, seed: str) -> None:
        self.rng = DetRNG(f"agent/random/{seed}")

    def solve(self, public: dict[str, Any], budget: int, experiment: Experiment,
              get_queries: Callable[[], list[list[int]]]) -> list[list[int]]:
        a, v = public["A"], public["V"]
        seen = _random_experiments(self.rng.derive("exp"), a, v, budget, experiment)
        g = self.rng.derive("guess")
        return [list(seen.get(tuple(q)) or [g.randbelow(v) for _ in range(a)])
                for q in get_queries()]


class IdentityHeuristic:
    name = "identity"

    def __init__(self, seed: str) -> None:
        self.rng = DetRNG(f"agent/identity/{seed}")

    def solve(self, public: dict[str, Any], budget: int, experiment: Experiment,
              get_queries: Callable[[], list[list[int]]]) -> list[list[int]]:
        a, v = public["A"], public["V"]
        seen = _random_experiments(self.rng.derive("exp"), a, v, budget, experiment)
        return [list(seen.get(tuple(q), tuple(q))) for q in get_queries()]


def _rule_space(a: int, v: int, grammar: str = "inc") -> list[Rule]:
    return [(c, val, t, k) for c in range(a) for val in range(v)
            for t in range(a) if t != c for k in K_RANGE[grammar](v)]


def _programs(a: int, v: int, max_len: int, grammar: str = "inc") -> Iterator[list[Rule]]:
    rules = _rule_space(a, v, grammar)
    for length in range(0, max_len + 1):
        for combo in product(rules, repeat=length):
            yield list(combo)


class ProgramSearch:
    name = "search"

    def __init__(self, seed: str, max_len: int = 3, max_programs: int | None = None) -> None:
        self.rng = DetRNG(f"agent/search/{seed}")
        self.max_len = max_len
        self.max_programs = max_programs
        self.programs_checked = 0  # compute actually used, reported alongside results

    def solve(self, public: dict[str, Any], budget: int, experiment: Experiment,
              get_queries: Callable[[], list[list[int]]]) -> list[list[int]]:
        a, v = public["A"], public["V"]
        g = grammar_of(public)
        runner = RUNNERS[g]
        seen = _random_experiments(self.rng.derive("exp"), a, v, budget, experiment)
        obs = list(seen.items())
        consistent: list[list[Rule]] = []
        shortest: int | None = None
        for prog in _programs(a, v, self.max_len, g):
            if self.max_programs is not None and self.programs_checked >= self.max_programs:
                break
            if shortest is not None and len(prog) > shortest:
                break  # Occam: keep only the shortest consistent length
            self.programs_checked += 1
            if all(runner(prog, x, v) == y for x, y in obs):
                consistent.append(prog)
                shortest = len(prog)
        queries = get_queries()
        if not consistent:  # fall back to the identity heuristic
            return [list(seen.get(tuple(q), tuple(q))) for q in queries]
        answers = []
        for q in queries:
            tq = tuple(q)
            if tq in seen:
                answers.append(list(seen[tq]))
                continue
            votes = Counter(runner(p, tq, v) for p in consistent)
            answers.append(list(votes.most_common(1)[0][0]))
        return answers


class StateSearch:
    """Exact equivalent of Occam ProgramSearch, made fast by merging equivalent prefixes.

    Two rule prefixes that leave every observed input *and* every query in the same
    intermediate state behave identically under any continuation, so they are merged
    and counted with multiplicity. The set of consistent programs and their query votes
    is therefore exactly that of brute-force enumeration (tested), at a cost bounded by
    the number of distinct states instead of |rules|^L. Ties are broken by the
    lexicographically smallest output (order-independent). Truncation is by max_len
    only (the monotone ladder, RD-022).

    shortcut: merging helps only while few vectors are tracked (small budgets); with
    near-exhaustive budgets the state count approaches the program count. Upgrade to
    constraint propagation if references are needed at budgets >= ~20 with R >= 4.
    """

    name = "state_search"

    def __init__(self, seed: str, max_len: int = 6, max_states: int | None = None) -> None:
        self.rng = DetRNG(f"agent/search/{seed}")  # same experiment stream as ProgramSearch
        self.max_len = max_len
        self.max_states = max_states  # memory guard: abort the search (compute exhausted)
        self.states_expanded = 0  # compute actually used
        self.exhausted = False

    def solve(self, public: dict[str, Any], budget: int, experiment: Experiment,
              get_queries: Callable[[], list[list[int]]]) -> list[list[int]]:
        a, v = public["A"], public["V"]
        seen = _random_experiments(self.rng.derive("exp"), a, v, budget, experiment)
        queries = [tuple(q) for q in get_queries()]
        obs_in = list(seen)
        target = tuple(seen[x] for x in obs_in)
        start = tuple(obs_in) + tuple(queries)
        n_obs = len(obs_in)
        g = grammar_of(public)
        runner = RUNNERS[g]
        rules = _rule_space(a, v, g)
        frontier: dict[tuple[Vec, ...], int] = {start: 1}
        for _length in range(self.max_len + 1):
            hits = {s: c for s, c in frontier.items() if s[:n_obs] == target}
            if hits:
                votes: list[Counter[Vec]] = [Counter() for _ in queries]
                for s, c in hits.items():
                    for i, out in enumerate(s[n_obs:]):
                        votes[i][out] += c
                answers = []
                for q, cnt in zip(queries, votes, strict=True):
                    if q in seen:
                        answers.append(list(seen[q]))
                        continue
                    top = max(cnt.values())
                    answers.append(list(min(o for o, k in cnt.items() if k == top)))
                return answers
            nxt: dict[tuple[Vec, ...], int] = {}
            if self.max_states is not None and len(frontier) * len(rules) > self.max_states:
                self.exhausted = True
                break
            for s, c in frontier.items():
                self.states_expanded += 1
                for rule in rules:
                    ns = tuple(runner([rule], x, v) for x in s)
                    nxt[ns] = nxt.get(ns, 0) + c
            frontier = nxt
        return [list(seen.get(q, q)) for q in queries]  # nothing consistent: identity fallback


def _inverse_step(rule: Rule, y: tuple[int, ...], v: int) -> tuple[int, ...]:
    """Undo one conditional increment. Exact because the rule never changes its own
    condition attribute (t != c), so "did it fire" is readable after the fact."""
    c, val, t, k = rule
    if y[c] != val:
        return y
    z = list(y)
    z[t] = (z[t] - k) % v
    return tuple(z)


class MeetInTheMiddleSearch:
    """Exact shortest-consistent-program search for hrd by meet-in-the-middle.

    Every hrd rule is a bijection on {0..V-1}^A (see _inverse_step), so a program of
    length L = l1 + l2 is consistent iff applying its first l1 rules to the observed
    inputs gives the same vectors as undoing its last l2 rules from the observed
    outputs. Forward and backward frontiers are merged by state, so cost is about
    2 * |rules|^(L/2) instead of |rules|^L. Among consistent programs of the shortest
    length, the first found in a fixed enumeration order is used (deterministic
    Occam tie-break; unlike ProgramSearch it does not vote over all of them).
    """

    name = "mitm"

    def __init__(self, seed: str, max_len: int = 6, max_states: int = 2_000_000) -> None:
        self.seed = seed
        self.rng = DetRNG(f"agent/search/{seed}")  # same experiment stream as ProgramSearch
        self.max_len, self.max_states = max_len, max_states
        self.states = 0
        self.exhausted = False

    def _frontiers(self, start: tuple[Vec, ...], rules: list[Rule], v: int, depth: int,
                   inverse: bool) -> list[dict[tuple[Vec, ...], list[Rule]]]:
        levels: list[dict[tuple[Vec, ...], list[Rule]]] = [{start: []}]
        for _ in range(depth):
            nxt: dict[tuple[Vec, ...], list[Rule]] = {}
            for st, prog in levels[-1].items():
                for r in rules:
                    if inverse:
                        ns = tuple(_inverse_step(r, x, v) for x in st)
                        np_ = [r] + prog  # undoing r first means r is the LAST rule
                    else:
                        ns = tuple(run([r], x, v) for x in st)
                        np_ = prog + [r]
                    if ns not in nxt:
                        nxt[ns] = np_
            self.states += len(nxt)
            if self.states > self.max_states:
                self.exhausted = True
                levels.append(nxt)
                return levels
            levels.append(nxt)
        return levels

    def solve(self, public: dict[str, Any], budget: int, experiment: Experiment,
              get_queries: Callable[[], list[list[int]]]) -> list[list[int]]:
        if grammar_of(public) != "inc":  # only increments are invertible; fall back, exactly
            fallback = StateSearch(self.seed, max_len=self.max_len, max_states=self.max_states)
            out = fallback.solve(public, budget, experiment, get_queries)
            self.states, self.exhausted = fallback.states_expanded, fallback.exhausted
            return out
        a, v = public["A"], public["V"]
        seen = _random_experiments(self.rng.derive("exp"), a, v, budget, experiment)
        queries = [tuple(q) for q in get_queries()]
        xs = tuple(seen)
        ys = tuple(seen[x] for x in xs)
        rules = _rule_space(a, v)
        fwd = self._frontiers(xs, rules, v, (self.max_len + 1) // 2, inverse=False)
        bwd = self._frontiers(ys, rules, v, self.max_len // 2, inverse=True)
        best: list[Rule] | None = None
        for length in range(self.max_len + 1):
            for l1 in range(min(length, len(fwd) - 1), -1, -1):
                l2 = length - l1
                if l2 >= len(bwd):
                    continue
                f, b = fwd[l1], bwd[l2]
                small, large = (f, b) if len(f) <= len(b) else (b, f)
                for st in small:
                    if st in large:
                        best = f[st] + b[st]
                        break
                if best is not None:
                    break
            if best is not None:
                break
        if best is None:
            return [list(seen.get(q, q)) for q in queries]
        return [list(seen[q]) if q in seen else list(run(best, q, v)) for q in queries]
