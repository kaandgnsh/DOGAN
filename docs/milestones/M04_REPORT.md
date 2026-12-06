# M04 Report — engine implementation complete

## Done

- Package skeleton `dogan-eval` (import `dogan`). No runtime dependencies.
  Dev tools: pytest, hypothesis, ruff, mypy (strict).
- `dogan.core.rng.DetRNG`: SHA-256 counter-mode RNG, independent of the
  Python version, with a pinned known-answer vector.
- `dogan.core.types`: `Feature`, `Certificate` (validated; unknown = None,
  never guessed), `Instance` (hidden part kept out of `repr`; stable
  `instance_id` and `content_hash`), `Outcome` (with `INVALID_INTERFACE`
  kept separate, OQ-3).
- `dogan.core.generator.Generator`: the family contract (deterministic
  `sample`, `verify`).
- `dogan.integrity.commit`: commit-reveal with nonce; private seed files
  0600 outside the repo; no overwrite.
- `dogan.universes.hrd` v1: Hidden Rule Discovery (MVP-A). Declared features
  A, V, R (size) and D (composition), sampled orthogonally under D ≤ R. One
  fresh program per item (RD-018). D is exact, and **no subset of rules is
  removable without changing F**.

## Tests (real results)

`uv run --group dev pytest`: 19 passed. `ruff check`: clean.
`mypy --strict`: clean. This includes cross-process determinism under three
PYTHONHASHSEED values against a pinned content hash, plus property tests
(60 random parameter/seed cases).

## Findings during implementation

- **The single-rule liveness check was insufficient.** With V = 2, two
  identical increments cancel. Each rule looks live alone, but the program is
  the identity, so the declared R would overstate the real structure. The
  check now requires that *no non-empty subset* is removable. A test case
  pins it.
- **Infeasible cells.** With seed "feas" and 20,000 rejection tries, 9 of 210
  (A, V, R, D) cells produced no valid program: (2,2,3,1), (2,2,4,1),
  (2,2,5,1), (2,2,5,2), (2,2,6,1), (2,2,6,2), (2,2,6,3), (3,2,6,1),
  (6,2,6,6). Failure is reported as an error, never silently replaced. The
  experimental design must exclude these cells or treat them as
  "not sampleable".

## Deviations from MVP_SCOPE

- MVP_SCOPE planned an *exact* minimum number of distinguishing experiments
  as the certificate. In hrd v1 that minimum needs hypothesis elimination
  over the rule grammar, which is intractable beyond small R. The certificate
  therefore carries only the exhaustive upper bound V^A, with the lower bound
  `None` (unknown). This is recorded as OQ-11. Plan: exact values for small
  cells (R ≤ 2) via the eliminator reference agent in M06; bounds otherwise.

## Next

Reference agents for hrd (random, one-attribute-at-a-time heuristic,
consistent-program search with budget truncation, RV-1), then the `isa`
generator.

## Update 2026-11-29: `isa` v1 (MVP-C)

- `dogan.universes.isa`: a generated register machine. Opcode names are
  random tokens. Hidden semantics are drawn from {affine (a·x + b·y + c) mod 8,
  x XOR (y + c)}. The target is the r0 of a planted P-instruction program.
  Verification is exhaustive over all 64 inputs. Declared features: K
  registers, N opcodes (size) and P planted length (composition).
- Certificate: planted upper bound P, plus an **exact optimum** from a
  state-merging BFS superoptimiser.
- Validity: the target is non-constant and not an input projection, and the
  optimum is ≥ 2.
- Feasibility: all 60 (K, N, P) cells sample with seed "feas"; the optimum is
  known in all 60 (42 s total).
- Not yet done: p_win_random for random programs (None); the harness and
  reference agents for isa; the H9 adversarial invalid-candidate set.

## Update 2026-11-29: `xfer` v1 (MVP-B), isa v2, CLI

- `dogan.universes.xfer`: a hidden Moore machine, checked exactly to be
  minimal and fully reachable. It has two surfaces (tokens, colours), and
  `sample_triple` returns (learn, test-same-structure, control).
- Feature constraints are derived, not guessed: Dd ≤ S − 2, and Dd = 0
  requires S ≤ the number of labels. Every allowed cell is sampleable
  (tested).
- isa v2 targets the certified optimum (RD-025). O is limited to ≤ 4 because
  certifying 5 is too slow (documented shortcut).
- Reference agents exist for all three families. One shared LLM protocol is
  used by all of them, and the `dogan` CLI covers every family × model spec.

## Closeout 2026-12-05

- The current CLI generators are hrd v1, hrd-set v1, isa v4 and xfer v2.
  Earlier generator versions remain available for reproduction.
- The split primitives cover deterministic assignment, hrd skin and structure
  holdouts, and a separate hrd-set grammar. Commit-reveal and the saved seed
  commitments are in place. Generator acceptance and discriminant validation
  continue under M05 and M06.
