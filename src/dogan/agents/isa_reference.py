"""Episode runner and reference agents for `isa` (MVP-C). Agents never read `hidden`.

Episode: the system sees the public spec plus the target on N_EXAMPLES example
inputs. It may run up to `budget` experiments (program, inputs) -> final registers,
then submits one program, verified exhaustively on all inputs (generalisation
from examples is required).

Agents:
- RandomProgram   submits a random program of length 1..L (no experiments).
- InferAndSearch  learns each opcode's hidden semantics by hypothesis elimination
                  over the disclosed-by-construction hypothesis class (affine/xor mod M),
                  spending `probes` experiments per opcode, then finds the shortest
                  program consistent with the examples under the surviving hypotheses
                  (state-merging BFS). `probes` is the monotone strength ladder (RD-022).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from itertools import product
from typing import Any

from dogan.core.rng import DetRNG
from dogan.core.types import Instance, Outcome
from dogan.universes.isa import INPUTS, AlgorithmicDiscovery, M, Op, apply

N_EXAMPLES = 8
Run = Callable[[list[list[Any]], list[int]], list[int] | None]


@dataclass(frozen=True)
class IsaEpisode:
    instance_id: str
    agent: str
    outcome: Outcome
    experiments_used: int
    program_length: int | None
    quality: float | None
    distinct_experiments: int = 0


class BudgetExceeded(Exception):
    pass


def examples(inst: Instance) -> Any:
    """The task statement: N_EXAMPLES target values per target, chosen deterministically.

    Single-target versions (v1, v2) return one list of (inputs, value) pairs; v3 returns
    one such list per target.
    """
    rng = DetRNG(f"isa-examples/{inst.instance_id}")
    xs = rng.sample(INPUTS, N_EXAMPLES)
    if "targets" not in inst.hidden:
        tgt = inst.hidden["target"]
        return [(list(x), tgt[INPUTS.index(x)]) for x in xs]
    return [[(list(x), t[INPUTS.index(x)]) for x in xs] for t in inst.hidden["targets"]]


def run_isa_episode(gen: AlgorithmicDiscovery, inst: Instance, agent: Any, budget: int
                    ) -> IsaEpisode:
    used = 0
    distinct: set[str] = set()

    def experiment(program: list[list[Any]], inputs: list[int]) -> list[int] | None:
        nonlocal used
        if used >= budget:
            raise BudgetExceeded
        used += 1
        distinct.add(repr((program, inputs)))
        return gen.run_program(inst, program, inputs)

    try:
        prog = agent.solve(dict(inst.public), examples(inst), budget, experiment)
        outcome = gen.verify(inst, prog)
    except BudgetExceeded:
        prog, outcome = None, Outcome.INVALID_INTERFACE
    q = gen.quality(inst, prog) if outcome is Outcome.SUCCESS else None
    if isinstance(prog, list) and prog and isinstance(prog[0], list) and prog[0] \
            and isinstance(prog[0][0], list):
        length: int | None = sum(len(p) for p in prog)  # v3: total over targets
    else:
        length = len(prog) if isinstance(prog, list) else None
    return IsaEpisode(inst.instance_id, agent.name, outcome, used, length, q, len(distinct))


class RandomProgram:
    name = "random_program"

    def __init__(self, seed: str, max_len: int = 5) -> None:
        self.rng, self.max_len = DetRNG(f"agent/isa-random/{seed}"), max_len

    def _one(self, k: int, names: list[str]) -> list[Any]:
        return [[self.rng.choice(names), self.rng.randbelow(k), self.rng.randbelow(k)]
                for _ in range(self.rng.randint(1, self.max_len))]

    def solve(self, public: dict[str, Any], ex: Any, budget: int, experiment: Run) -> list[Any]:
        k, names = public["registers"], public["opcodes"]
        if public.get("n_targets"):
            return [self._one(k, names) for _ in range(public["n_targets"])]
        return self._one(k, names)


HYPOTHESES: list[Op] = ([("affine", a, b, c) for a in range(1, M) for b in range(1, M)
                         for c in range(M)] + [("xor", 0, 0, c) for c in range(M)])


class InferAndSearch:
    def __init__(self, seed: str, probes: int = 4, max_len: int = 5,
                 max_states: int = 300_000, fast: bool = False) -> None:
        self.rng = DetRNG(f"agent/isa-infer/{seed}")
        self.probes, self.max_len, self.max_states = probes, max_len, max_states
        # fast=True: vectorised BFS with program reconstruction (needed for O >= 5).
        # Default False keeps EXP-007/008 byte-reproducible (tie-breaks may differ).
        self.fast = fast
        self.name = f"infer_p{probes}" + ("_fast" if fast else "")

    def solve(self, public: dict[str, Any], ex: Any, budget: int,
              experiment: Run) -> list[Any] | None:
        names, k = public["opcodes"], public["registers"]
        per_op = max(0, min(self.probes, budget // max(1, len(names))))
        semantics: list[list[Op]] = []
        for nm in names:
            cands = list(HYPOTHESES)
            for x, y in self.rng.sample(list(product(range(M), repeat=2)), per_op):
                regs = experiment([[nm, 0, 1]], [x, y])  # r0 := f(r0, r1)
                if regs is not None:
                    cands = [h for h in cands if apply(h, x, y) == regs[0]]
            semantics.append(cands)
        # one hypothesis per opcode: simplest-first (sorted order) among survivors
        ops = [c[0] for c in semantics]
        if public.get("n_targets"):  # v3: reuse the learned semantics for every target
            progs = [self._search(ops, names, k, e) for e in ex]
            return None if any(p is None for p in progs) else progs
        return self._search(ops, names, k, ex)

    def _search(self, ops: list[Op], names: list[str], k: int,
                ex: list[tuple[list[int], int]]) -> list[Any] | None:
        if self.fast:
            return self._search_np(ops, names, k, ex)
        return self._search_tuple(ops, names, k, ex)

    def _search_np(self, ops: list[Op], names: list[str], k: int,
                   ex: list[tuple[list[int], int]]) -> list[Any] | None:
        """Shortest program consistent with the examples, vectorised over BFS levels.

        Each level keeps (states, parent index, instruction index) so the program is
        reconstructed by walking parents back from the first state that matches.
        """
        import numpy as np

        m = len(ex)
        start = np.zeros((1, k, m), dtype=np.uint8)
        for j, (x, _t) in enumerate(ex):
            start[0, :len(x), j] = x
        tgt = np.array([t for _, t in ex], dtype=np.uint8)
        instrs = [(o, d, s) for o in range(len(ops)) for d in range(k) for s in range(k)]
        width = k * m

        def key(arr: Any) -> Any:
            return np.ascontiguousarray(arr.reshape(len(arr), width)).view(
                np.dtype((np.void, width))).ravel()

        levels = [start]
        parents: list[Any] = [np.array([-1])]
        moves: list[Any] = [np.array([-1])]
        seen = key(start)
        if np.array_equal(start[0, 0], tgt):
            return []
        for _length in range(1, self.max_len + 1):
            level = levels[-1]
            parts, par, mv = [], [], []
            for ii, (o, d, s) in enumerate(instrs):
                kind, a, b, c = ops[o]
                xv, yv = level[:, d, :].astype(np.int16), level[:, s, :].astype(np.int16)
                val = (a * xv + b * yv + c) % 8 if kind == "affine" else xv ^ ((yv + c) % 8)
                new = level.copy()
                new[:, d, :] = val.astype(np.uint8)
                parts.append(new)
                par.append(np.arange(len(level)))
                mv.append(np.full(len(level), ii))
            cand, cpar, cmv = np.concatenate(parts), np.concatenate(par), np.concatenate(mv)
            hit = np.nonzero(np.all(cand[:, 0, :] == tgt, axis=1))[0]
            if hit.size:
                idx, prog = int(hit[0]), [instrs[int(cmv[hit[0]])]]
                p_idx = int(cpar[idx])
                for lv in range(len(levels) - 1, 0, -1):
                    prog.append(instrs[int(moves[lv][p_idx])])
                    p_idx = int(parents[lv][p_idx])
                return [[names[o], d, s] for o, d, s in reversed(prog)]
            ck = key(cand)
            _, first = np.unique(ck, return_index=True)
            first = np.sort(first)  # deterministic: keep the earliest-generated copy
            fresh = first[~np.isin(ck[first], seen)]
            levels.append(cand[fresh])
            parents.append(cpar[fresh])
            moves.append(cmv[fresh])
            seen = np.concatenate([seen, ck[fresh]])
            if len(seen) > self.max_states or len(fresh) == 0:
                return None
        return None

    def _search_tuple(self, ops: list[Op], names: list[str], k: int,
                      ex: list[tuple[list[int], int]]) -> list[Any] | None:
        start = tuple(tuple(x + [0] * (k - len(x))) for x, _ in ex)
        target = tuple(t for _, t in ex)
        instrs = [(o, d, s) for o in range(len(ops)) for d in range(k) for s in range(k)]
        level: dict[tuple[tuple[int, ...], ...], list[tuple[int, int, int]]] = {start: []}
        seen = {start}
        for _ in range(self.max_len + 1):
            for st, prog in level.items():
                if tuple(r[0] for r in st) == target:
                    return [[names[o], d, s] for o, d, s in prog]
            nxt: dict[tuple[tuple[int, ...], ...], list[tuple[int, int, int]]] = {}
            for st, prog in level.items():
                for o, d, s in instrs:
                    new = tuple(r[:d] + (apply(ops[o], r[d], r[s]),) + r[d + 1:] for r in st)
                    if new not in seen:
                        seen.add(new)
                        nxt[new] = prog + [(o, d, s)]
                        if len(seen) > self.max_states:
                            return None  # compute exhausted
            level = nxt
        return None
