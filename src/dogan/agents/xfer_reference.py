"""Reference agents for `xfer` and the transfer episode protocol (H3). No hidden reads.

- TableLearner     learns from scratch: runs every action sequence of the longest
                   length k with A**k <= budget, groups prefixes of length <= m by their
                   observed future outputs (an observation table), and predicts queries by
                   walking the inferred machine. It exposes the learned model.
- TransferLearner  brings a model learned on another surface. On the test surface it
                   spends the budget on random sequences and keeps the action/label
                   bijections under which the prior model explains every observation;
                   it predicts with the prior model under a surviving bijection. If none
                   survives (the structure differs), it falls back to TableLearner on the
                   remaining budget.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from itertools import permutations, product
from typing import Any

from dogan.core.rng import DetRNG
from dogan.core.types import Instance, Outcome
from dogan.universes.xfer import StructuralTransfer

Observe = Callable[[list[str]], list[str] | None]


@dataclass(frozen=True)
class XferEpisode:
    instance_id: str
    agent: str
    outcome: Outcome
    experiments_used: int
    queries_correct: int
    distinct_experiments: int = 0


class BudgetExceeded(Exception):
    pass


def run_xfer_episode(gen: StructuralTransfer, inst: Instance, agent: Any, budget: int
                     ) -> XferEpisode:
    used = 0
    distinct: set[str] = set()

    def observe(seq: list[str]) -> list[str] | None:
        nonlocal used
        if used >= budget:
            raise BudgetExceeded
        used += 1
        distinct.add(repr(seq))
        return gen.observe(inst, seq)

    try:
        ans = agent.solve(dict(inst.public), budget, observe, lambda: gen.queries(inst))
        outcome = gen.verify(inst, ans)
    except BudgetExceeded:
        ans, outcome = None, Outcome.INVALID_INTERFACE
    correct = sum(a == e for a, e in zip(ans or [], inst.hidden["answers"], strict=False))
    return XferEpisode(inst.instance_id, agent.name, outcome, used, correct, len(distinct))


@dataclass
class Model:
    """Inferred machine in abstract terms: action index -> next class, class -> label index."""
    trans: dict[tuple[int, int], int] = field(default_factory=dict)
    label: dict[int, int] = field(default_factory=dict)

    def predict(self, seq: list[int]) -> int | None:
        c = 0
        out = None
        for a in seq:
            nxt = self.trans.get((c, a))
            if nxt is None:
                return None
            c = nxt
            out = self.label.get(c)
        return out


class TableLearner:
    name = "table"

    def __init__(self) -> None:
        self.model: Model | None = None

    def learn(self, public: dict[str, Any], budget: int, observe: Observe) -> Model:
        acts, labs = public["actions"], public["labels"]
        a = len(acts)
        k = 0
        while a ** (k + 1) <= budget:
            k += 1
        obs: dict[tuple[int, ...], int] = {}  # sequence -> label after its last action
        for seq in product(range(a), repeat=k):
            out = observe([acts[i] for i in seq]) if k else None
            if out is not None:
                for j in range(1, k + 1):
                    obs[seq[:j]] = labs.index(out[j - 1])
        m = k // 2
        fut = [s for j in range(1, k - m + 1) for s in product(range(a), repeat=j)]

        def sig(p: tuple[int, ...]) -> tuple[int | None, ...]:
            return tuple(obs.get(p + e) for e in fut)

        prefixes = [p for j in range(0, m + 1) for p in product(range(a), repeat=j)]
        cls: dict[tuple[int | None, ...], int] = {}
        of: dict[tuple[int, ...], int] = {}
        for p in prefixes:
            of[p] = cls.setdefault(sig(p), len(cls))
        model = Model()
        for p in prefixes:
            if p and p in obs:
                model.label[of[p]] = obs[p]
            if len(p) < m:
                for x in range(a):
                    model.trans[(of[p], x)] = of[p + (x,)]
        self.model = model
        return model

    def solve(self, public: dict[str, Any], budget: int, observe: Observe,
              get_queries: Callable[[], list[list[str]]]) -> list[str]:
        acts, labs = public["actions"], public["labels"]
        model = self.learn(public, budget, observe)
        common = Counter(model.label.values()).most_common(1)
        default = labs[common[0][0]] if common else labs[0]
        out = []
        for q in get_queries():
            pred = model.predict([acts.index(x) for x in q])
            out.append(labs[pred] if pred is not None else default)
        return out


class StateMergeLearner:
    """Infer a Mealy machine by folding prefixes with compatible observed outputs."""

    name = "state_merge"

    @staticmethod
    def _root(parent: list[int], state: int) -> int:
        while parent[state] != state:
            state = parent[state]
        return state

    @classmethod
    def _merge(cls, parent: list[int], edges: list[dict[str, tuple[str, int]]],
               first: int, second: int) -> bool:
        pairs = [(first, second)]
        while pairs:
            a, b = pairs.pop()
            a, b = sorted((cls._root(parent, a), cls._root(parent, b)))
            if a == b:
                continue
            parent[b] = a
            for action, (label, target) in edges[b].items():
                if action in edges[a]:
                    known_label, known_target = edges[a][action]
                    if known_label != label:
                        return False
                    pairs.append((known_target, target))
                else:
                    edges[a][action] = (label, target)
        return True

    def solve(self, public: dict[str, Any], budget: int, observe: Observe,
              get_queries: Callable[[], list[list[str]]]) -> list[str]:
        acts, labs = public["actions"], public["labels"]
        depth = 0
        while len(acts) ** (depth + 1) <= budget:
            depth += 1
        edges: list[dict[str, tuple[str, int]]] = [{}]
        lengths = [0]
        seen: Counter[str] = Counter()
        if depth:
            for seq in product(acts, repeat=depth):
                outputs = observe(list(seq))
                if outputs is None:
                    continue
                state = 0
                for action, label in zip(seq, outputs, strict=True):
                    if action not in edges[state]:
                        edges[state][action] = (label, len(edges))
                        edges.append({})
                        lengths.append(lengths[state] + 1)
                        seen[label] += 1
                    state = edges[state][action][1]

        parent = list(range(len(edges)))
        representatives = [0]
        for state in sorted(range(1, len(edges)), key=lengths.__getitem__):
            if parent[state] != state:
                continue
            for rep in representatives:
                trial_parent = parent.copy()
                trial_edges = [transitions.copy() for transitions in edges]
                if self._merge(trial_parent, trial_edges, rep, state):
                    parent, edges = trial_parent, trial_edges
                    break
            else:
                representatives.append(state)

        default = seen.most_common(1)[0][0] if seen else labs[0]
        predictions = []
        for query in get_queries():
            state, label = 0, default
            for action in query:
                transition = edges[state].get(action)
                if transition is None:
                    label = default
                    break
                label, target = transition
                state = self._root(parent, target)
            predictions.append(label)
        return predictions


class TransferLearner:
    name = "transfer"

    def __init__(self, prior: Model, seed: str) -> None:
        self.prior, self.rng = prior, DetRNG(f"agent/xfer-transfer/{seed}")
        self.mapping_found = False

    def solve(self, public: dict[str, Any], budget: int, observe: Observe,
              get_queries: Callable[[], list[list[str]]]) -> list[str]:
        acts, labs = public["actions"], public["labels"]
        a, nl = len(acts), len(labs)
        cands = [(pa, pl) for pa in permutations(range(a)) for pl in permutations(range(nl))]
        used = 0
        probes = max(0, budget // 2)  # keep half for a from-scratch fallback
        for _ in range(probes):
            seq = [self.rng.randbelow(a) for _ in range(4)]
            out = observe([acts[i] for i in seq])
            used += 1
            if out is None:
                continue
            got = [labs.index(o) for o in out]
            keep = []
            for pa, pl in cands:  # pa: surface action -> prior action; pl: prior label -> surface
                ok = True
                for j in range(1, len(seq) + 1):
                    pred = self.prior.predict([pa[x] for x in seq[:j]])
                    if pred is None or pl[pred] != got[j - 1]:
                        ok = False
                        break
                if ok:
                    keep.append((pa, pl))
            cands = keep
        queries = get_queries()
        if cands:
            self.mapping_found = True
            pa, pl = cands[0]
            out = []
            for q in queries:
                pred = self.prior.predict([pa[acts.index(x)] for x in q])
                out.append(labs[pl[pred]] if pred is not None else labs[0])
            return out
        fallback = TableLearner()
        remaining = budget - used
        return fallback.solve(public, remaining, observe, lambda: queries)


class MajorityLabel:
    """No-model baseline (RD-026): spend the budget on random sequences, then answer every
    query with the most frequently observed label. Per-query accuracy of any system on xfer
    is interpreted relative to this baseline on the same items."""

    name = "majority"

    def __init__(self, seed: str) -> None:
        self.rng = DetRNG(f"agent/xfer-majority/{seed}")

    def solve(self, public: dict[str, Any], budget: int, observe: Observe,
              get_queries: Callable[[], list[list[str]]]) -> list[str]:
        acts, labs = public["actions"], public["labels"]
        seen: Counter[str] = Counter()
        for _ in range(budget):
            out = observe([self.rng.choice(acts) for _ in range(4)])
            if out:
                seen.update(out)
        top = seen.most_common(1)[0][0] if seen else labs[0]
        return [top for _ in get_queries()]
