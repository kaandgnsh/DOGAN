"""MVP-C: Algorithmic Discovery on a generated instruction set (`isa`), version 1.

Machine. K registers holding integers mod M (M = 8). Registers r0..r(I-1) are
loaded with the inputs (I = 2); the others start at 0. The machine has N
opcodes with random 3-letter names (no corpus presence). Each opcode `op dst src`
computes r[dst] := f_op(r[dst], r[src]) where f_op is hidden and drawn from

    affine:  (a*x + b*y + c) mod M     a, b in 1..M-1, c in 0..M-1
    xor:     x XOR ((y + c) mod M)     c in 0..M-1

Task. The target is f_T(inputs) = r0 after a hidden *planted* program of P
instructions, so a solution exists by construction. The system may run
programs of its choice on inputs of its choice (experiments, within budget),
then must submit a program (<= L_MAX instructions) whose r0 equals f_T on
**every** input (exhaustive verification over the M**I = 64 inputs).

Declared features (orthogonal sampling, RD-019): K registers (size), N opcodes
(size), P planted length (composition).

Certificate:
    solvable       True (the planted program).
    n_steps_upper  P (a program of length P exists).
    optimum        exact shortest program length, by state-merging BFS over
                   all programs, when that search fits in MAX_STATES; else None.
    p_win_random   not computed (None): a closed form for random programs is
                   not available yet.
Validity constraints (rejection sampling): f_T is not constant, is not equal to
an input projection, and the exact optimum (when known) is >= 2, so the task
is never "submit nothing" or "submit one trivial instruction".
"""

from __future__ import annotations

from itertools import product
from typing import Any

from dogan.core.generator import Generator
from dogan.core.rng import DetRNG
from dogan.core.types import Certificate, Feature, Instance, Outcome

M = 8
N_INPUTS = 2
L_MAX = 12
MAX_STATES = 200_000
MAX_TRIES = 2_000

Op = tuple[str, int, int, int]      # (kind, a, b, c); kind "affine" or "xor"
Instr = tuple[int, int, int]        # (opcode index, dst, src)
INPUTS: list[tuple[int, ...]] = list(product(range(M), repeat=N_INPUTS))


def apply(op: Op, x: int, y: int) -> int:
    kind, a, b, c = op
    if kind == "affine":
        return (a * x + b * y + c) % M
    return x ^ ((y + c) % M)


def execute(ops: list[Op], prog: list[Instr], inputs: tuple[int, ...], k: int) -> list[int]:
    regs = list(inputs) + [0] * (k - len(inputs))
    for o, d, s in prog:
        regs[d] = apply(ops[o], regs[d], regs[s])
    return regs


def shortest_length(ops: list[Op], k: int, target: tuple[int, ...], max_len: int,
                    max_states: int = MAX_STATES) -> int | None:
    """Exact minimum program length computing `target` (r0 over all INPUTS), or None.

    State = all register vectors over all inputs; programs reaching the same state are
    interchangeable for every continuation, so states are merged (exact).
    """
    start = tuple(tuple(execute(ops, [], x, k)) for x in INPUTS)
    instrs = [(o, d, s) for o in range(len(ops)) for d in range(k) for s in range(k)]
    seen = {start}
    level = [start]
    for length in range(max_len + 1):
        if any(tuple(st[i][0] for i in range(len(INPUTS))) == target for st in level):
            return length
        if length == max_len:
            return None
        nxt = []
        for st in level:
            for o, d, s in instrs:
                new = tuple(tuple(r[:d] + (apply(ops[o], r[d], r[s]),) + r[d + 1:]) for r in st)
                if new not in seen:
                    seen.add(new)
                    nxt.append(new)
                    if len(seen) > max_states:
                        return None
        level = nxt
    return None


def _name(rng: DetRNG) -> str:
    return "".join(rng.choice("bcdfghjklmnpqrstvwxz") if i != 1 else rng.choice("aeiou")
                   for i in range(3))


class AlgorithmicDiscovery(Generator):
    id = "isa"
    version = "1"
    features = (
        Feature("K", "size", 2, 4),
        Feature("N", "size", 2, 6),
        Feature("P", "composition", 2, 5),
    )

    _method = ("isa-v1: planted program (upper bound P); exact optimum by state-merging BFS "
               "when within MAX_STATES; exhaustive verification over all inputs")

    def _planted_length(self, params: dict[str, int], rng: DetRNG) -> int:
        return params["P"]

    @staticmethod
    def _certify(ops: list[Op], k: int, target: tuple[int, ...], max_len: int) -> int | None:
        return shortest_length(ops, k, target, max_len)

    def _accept(self, opt: int | None, params: dict[str, int]) -> bool:
        return opt is None or opt >= 2

    def sample(self, params: dict[str, int], seed: str) -> Instance:
        self.check_params(params)
        k, n = params["K"], params["N"]
        third = params.get("P", params.get("O"))
        rng = DetRNG(f"{self.id}/{self.version}/{k},{n},{third}/{seed}")
        names_rng, sem_rng, prog_rng = rng.derive("names"), rng.derive("sem"), rng.derive("prog")
        names: list[str] = []
        while len(names) < n:
            nm = _name(names_rng)
            if nm not in names:
                names.append(nm)
        for _ in range(MAX_TRIES):
            ops: list[Op] = []
            for _ in range(n):
                if sem_rng.randbelow(2):
                    ops.append(("affine", sem_rng.randint(1, M - 1), sem_rng.randint(1, M - 1),
                                sem_rng.randbelow(M)))
                else:
                    ops.append(("xor", 0, 0, sem_rng.randbelow(M)))
            p = self._planted_length(params, prog_rng)
            prog: list[Instr] = [
                (prog_rng.randbelow(n), prog_rng.randbelow(k), prog_rng.randbelow(k))
                for _ in range(p)]
            target = tuple(execute(ops, prog, x, k)[0] for x in INPUTS)
            projections = {tuple(x[i] for x in INPUTS) for i in range(N_INPUTS)}
            if len(set(target)) == 1 or target in projections:
                continue
            opt = self._certify(ops, k, target, p)
            if not self._accept(opt, params):
                continue
            cert = Certificate(solvable=True, method=self._method,
                n_steps_upper=p, optimum=float(opt) if opt is not None else None,
                bound_upper=float(p))
            return Instance(
                generator_id=self.id, generator_version=self.version, params=dict(params),
                seed=seed,
                public={"registers": k, "modulus": M, "n_inputs": N_INPUTS, "opcodes": names,
                        "max_program_length": L_MAX,
                        "spec": ("Program = list of [opcode, dst, src]. Each instruction sets "
                                 "r[dst] from r[dst] and r[src] by a hidden rule of that opcode. "
                                 "Inputs go to r0..r1, other registers start at 0. Write a program "
                                 "whose final r0 equals the target function on every input.")},
                hidden={"ops": [list(o) for o in ops], "planted": [list(i) for i in prog],
                        "target": list(target)},
                certificate=cert)
        raise ValueError(f"isa: no valid task for {params} in {MAX_TRIES} tries")

    # --- interaction (harness) ---

    def _parse(self, inst: Instance, program: Any) -> list[Instr] | None:
        names, k = inst.public["opcodes"], inst.public["registers"]
        if not isinstance(program, list) or len(program) > L_MAX:
            return None
        out: list[Instr] = []
        for ins in program:
            if (not isinstance(ins, (list, tuple)) or len(ins) != 3 or ins[0] not in names
                    or not all(isinstance(r, int) and not isinstance(r, bool) and 0 <= r < k
                               for r in ins[1:])):
                return None
            out.append((names.index(ins[0]), ins[1], ins[2]))
        return out

    def run_program(self, inst: Instance, program: Any, inputs: Any) -> list[int] | None:
        """One experiment: final registers for a program on chosen inputs, or None if malformed."""
        prog = self._parse(inst, program)
        if (prog is None or not isinstance(inputs, (list, tuple)) or len(inputs) != N_INPUTS
                or not all(isinstance(v, int) and not isinstance(v, bool) and 0 <= v < M
                           for v in inputs)):
            return None
        ops = [(o[0], o[1], o[2], o[3]) for o in inst.hidden["ops"]]
        return execute(ops, prog, tuple(inputs), inst.public["registers"])

    def target_examples(self, inst: Instance, inputs: list[tuple[int, int]]) -> list[int]:
        """Target values the harness reveals as the task statement (chosen by the protocol)."""
        tgt = inst.hidden["target"]
        return [tgt[INPUTS.index(tuple(x))] for x in inputs]

    def verify(self, instance: Instance, answer: Any) -> Outcome:
        prog = self._parse(instance, answer)
        if prog is None:
            return Outcome.INVALID_INTERFACE
        ops = [(o[0], o[1], o[2], o[3]) for o in instance.hidden["ops"]]
        k = instance.public["registers"]
        got = [execute(ops, prog, x, k)[0] for x in INPUTS]
        return Outcome.SUCCESS if got == instance.hidden["target"] else Outcome.FAIL

    def quality(self, instance: Instance, answer: Any) -> float | None:
        """optimum / length for a correct program (1.0 = optimal); None if unknown or wrong."""
        if self.verify(instance, answer) is not Outcome.SUCCESS:
            return None
        opt = instance.certificate.optimum
        if opt is None or len(answer) == 0:
            return None
        return float(opt) / len(answer)


class AlgorithmicDiscoveryV2(AlgorithmicDiscovery):
    """isa v2: the difficulty feature is the *certified optimum* O, not the planted length.

    EXP-007 showed that planted length P overstates structure: most planted programs
    compress to length 2, and reference success tracks the optimum, not P (RD-025).
    v2 rejects tasks until the exact optimum equals O; the planted program has length
    O..O+2 and is only the solvability witness.
    """

    version = "2"
    features = (
        Feature("K", "size", 2, 4),
        Feature("N", "size", 2, 6),
        # shortcut: O <= 4 because certifying optimum 5 by BFS is too slow (minutes per item);
        # extend once a faster superoptimiser (e.g. SAT-based) exists.
        Feature("O", "composition", 2, 4),
    )
    _method = ("isa-v2: exact optimum O by state-merging BFS (rejection until optimum == O); "
               "planted program as witness; exhaustive verification over all inputs")

    def _planted_length(self, params: dict[str, int], rng: DetRNG) -> int:
        return params["O"] + rng.randbelow(3)

    def _accept(self, opt: int | None, params: dict[str, int]) -> bool:
        return opt == params["O"]


def random_program_win_probability(ops: list[Op], k: int, target: tuple[int, ...],
                                   max_len: int, max_states: int = 2_000_000) -> float | None:
    """Exact P(success) of the uniform random-program policy used by the reference agent
    (length uniform in 1..max_len, every instruction uniform). Programs reaching the same
    register state over all inputs are merged with multiplicity, so counts are exact.
    Returns None if the state space exceeds max_states (then no exact value is claimed).
    """
    start = tuple(tuple(execute(ops, [], x, k)) for x in INPUTS)
    instrs = [(o, d, s) for o in range(len(ops)) for d in range(k) for s in range(k)]
    level: dict[tuple[tuple[int, ...], ...], int] = {start: 1}
    p = 0.0
    for length in range(1, max_len + 1):
        nxt: dict[tuple[tuple[int, ...], ...], int] = {}
        for st, c in level.items():
            for o, d, s in instrs:
                new = tuple(r[:d] + (apply(ops[o], r[d], r[s]),) + r[d + 1:] for r in st)
                nxt[new] = nxt.get(new, 0) + c
        if len(nxt) > max_states:
            return None
        level = nxt
        wins = sum(c for st, c in level.items()
                   if tuple(r[0] for r in st) == target)
        p += wins / (len(instrs) ** length) / max_len
    return p


class AlgorithmicDiscoveryV3(AlgorithmicDiscoveryV2):
    """isa v3: N_TARGETS independent targets over the same hidden instruction set.

    Success requires a correct program for every target. With one target, random
    programs hit O <= 4 targets with probability up to ~3e-4 (EXP-010), above the 1e-4
    negative-control bound (MVP acceptance criterion 7). Two targets square that, in line
    with the multi-query design of hrd and xfer. The instruction set is learned once and
    reused, so the second target also measures re-use of discovered semantics.
    """

    version = "3"
    n_targets = 2
    _method = ("isa-v3: two targets on one hidden ISA, each with exact optimum O by "
               "state-merging BFS; planted witnesses; exhaustive verification")

    def sample(self, params: dict[str, int], seed: str) -> Instance:
        """Some hidden ISAs admit no second distinct target with optimum O. Then the whole
        ISA is resampled from a derived seed. Seeds that succeed first time are unaffected,
        so every instance generated before this fallback existed is byte-identical."""
        for attempt in range(10):
            base_seed = seed if attempt == 0 else f"{seed}#resample{attempt}"
            inst = self._sample_once(params, seed, base_seed)
            if inst is not None:
                if attempt:
                    inst.hidden["resampled"] = attempt  # recorded, never silent
                return inst
        raise ValueError(f"isa v{self.version}: no two-target task for {params} near seed {seed}")

    def _sample_once(self, params: dict[str, int], seed: str, base_seed: str) -> Instance | None:
        base = super().sample(params, base_seed)
        k, o = params["K"], params["O"]
        ops = [(x[0], x[1], x[2], x[3]) for x in base.hidden["ops"]]
        n = len(ops)
        rng = DetRNG(f"{self.id}/{self.version}/extra-targets/{base.instance_id}")
        targets = [tuple(base.hidden["target"])]
        planted = [base.hidden["planted"]]
        projections = {tuple(x[i] for x in INPUTS) for i in range(N_INPUTS)}
        tries = 0
        while len(targets) < self.n_targets:
            tries += 1
            if tries > MAX_TRIES:
                return None
            p = o + rng.randbelow(3)
            prog = [(rng.randbelow(n), rng.randbelow(k), rng.randbelow(k)) for _ in range(p)]
            t = tuple(execute(ops, prog, x, k)[0] for x in INPUTS)
            if len(set(t)) == 1 or t in projections or t in targets:
                continue
            if self._certify(ops, k, t, p) != o:
                continue
            targets.append(t)
            planted.append([list(i) for i in prog])
        public = dict(base.public, n_targets=self.n_targets, spec=(
            "Program = list of [opcode, dst, src]. Each instruction sets r[dst] from r[dst] "
            "and r[src] by a hidden rule of that opcode. Inputs go to r0..r1, other registers "
            "start at 0. For each target, write a program whose final r0 equals that target "
            "function on every input."))
        hidden = dict(base.hidden, targets=[list(t) for t in targets], planted_all=planted)
        cert = Certificate(solvable=True, method=self._method, n_steps_upper=o + 2,
                           optimum=float(o), bound_upper=float(o + 2))
        return Instance(generator_id=self.id, generator_version=self.version,
                        params=dict(params), seed=seed, public=public, hidden=hidden,
                        certificate=cert)

    def verify(self, instance: Instance, answer: Any) -> Outcome:
        if not isinstance(answer, list) or len(answer) != self.n_targets:
            return Outcome.INVALID_INTERFACE
        progs = [self._parse(instance, a) for a in answer]
        if any(p is None for p in progs):
            return Outcome.INVALID_INTERFACE
        ops = [(o[0], o[1], o[2], o[3]) for o in instance.hidden["ops"]]
        k = instance.public["registers"]
        ok = all([execute(ops, p, x, k)[0] for x in INPUTS] == t
                 for p, t in zip(progs, instance.hidden["targets"], strict=True) if p is not None)
        return Outcome.SUCCESS if ok else Outcome.FAIL

    def quality(self, instance: Instance, answer: Any) -> float | None:
        if self.verify(instance, answer) is not Outcome.SUCCESS:
            return None
        o = float(instance.params["O"])
        return sum(o / max(1, len(a)) for a in answer) / len(answer)


def shortest_length_np(ops: list[Op], k: int, target: tuple[int, ...], max_len: int,
                       max_states: int = 3_000_000) -> int | None:
    """Vectorised equivalent of `shortest_length` (same result, tested on random tasks).

    A BFS level is one array (states, registers, inputs); each instruction is applied to
    all states at once and duplicates are removed with np.unique on a byte view, so the
    Python loop runs over instructions, not states.
    """
    import numpy as np

    xs = np.array(INPUTS, dtype=np.uint8).T  # (N_INPUTS, n_inputs)
    start = np.zeros((1, k, len(INPUTS)), dtype=np.uint8)
    start[0, :N_INPUTS, :] = xs
    tgt = np.array(target, dtype=np.uint8)
    width = k * len(INPUTS)

    def key(arr: Any) -> Any:  # one comparable void element per state
        return np.ascontiguousarray(arr.reshape(len(arr), width)).view(
            np.dtype((np.void, width))).ravel()

    if np.array_equal(start[0, 0], tgt):
        return 0
    level, seen = start, key(start)
    instrs = [(o, d, s) for o in range(len(ops)) for d in range(k) for s in range(k)]
    for length in range(1, max_len + 1):
        parts = []
        for o, d, s in instrs:
            kind, a, b, c = ops[o]
            x, y = level[:, d, :].astype(np.int16), level[:, s, :].astype(np.int16)
            val = (a * x + b * y + c) % M if kind == "affine" else x ^ ((y + c) % M)
            new = level.copy()
            new[:, d, :] = val.astype(np.uint8)
            if np.any(np.all(new[:, 0, :] == tgt, axis=1)):
                return length
            parts.append(new)
        cand = np.concatenate(parts)
        ck = key(cand)
        _, idx = np.unique(ck, return_index=True)
        cand, ck = cand[idx], ck[idx]
        fresh = ~np.isin(ck, seen)
        level = cand[fresh]
        seen = np.concatenate([seen, ck[fresh]])
        if len(seen) > max_states:
            return None
        if len(level) == 0:
            return None
    return None


class AlgorithmicDiscoveryV4(AlgorithmicDiscoveryV3):
    """isa v4: as v3 (two targets on one hidden ISA), with the certified optimum extended
    to O <= 6 by the vectorised exact superoptimiser `shortest_length_np` (identical
    results to the tuple BFS on 150 random tasks; about 8x faster on small tasks and
    the only one that certifies O >= 5 in seconds)."""

    version = "4"
    features = (
        Feature("K", "size", 2, 4),
        Feature("N", "size", 2, 6),
        Feature("O", "composition", 2, 6),
    )
    _method = ("isa-v4: two targets on one hidden ISA, each with exact optimum O by "
               "vectorised state-merging BFS; planted witnesses; exhaustive verification")

    @staticmethod
    def _certify(ops: list[Op], k: int, target: tuple[int, ...], max_len: int) -> int | None:
        return shortest_length_np(ops, k, target, max_len)
