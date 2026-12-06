# M05 — Research Preview acceptance status

Updated 2026-12-06. The checkout builds and runs as a research prototype.
Acceptance for the local Research Preview candidate applies to the scoped
reference frontier paths in [protocol amendment E3](../../protocols/ERRATA_v0.1.md#research-preview-scope).
Broader instrument acceptance remains a research goal.

| Criterion | Status | Evidence |
|---|---|---|
| C1 deterministic generation | Verified on pinned and sampled configurations | `tests/reproducibility/test_cross_process.py`, EXP-010 |
| C2 solvability and certificates | Verified on the acceptance sample | EXP-010; generator and certificate tests |
| C3 reference discrimination | Pass on declared paths | EXP-006b for hrd v1, EXP-013b for isa v4, EXP-018/019 and RD-040 for xfer v2 |
| C4 structural monotonicity | Pass on the scoped preview paths; broader validation open | EXP-021 supports the direction of R and O, EXP-029 shows ten xfer decreases, and EXP-030/031/035 leave other feature orderings unresolved |
| C5 verifier soundness | Scoped acceptance and adversarial evidence | EXP-010 and EXP-020/022; H9 scope is described in EXP-023 |
| C6 private material | Commitment manifest verified against the local secrets | `scripts/private_seed_manifest.py check`; public manifest under `protocols/` |
| C7 random-win threshold | Pass on the sampled non-tutorial acceptance configurations | EXP-010 and EXP-032, which checks current ISA v4 at O = 4 and 5 |
| C8 generator distinctness | Pass on the measured hrd/hrd-set proxy | EXP-028 and RD-042; shared source saves 45.11%, below the disqualification threshold, and output range separates the grammars |

The source distribution and wheel install the current prototype CLI, including
the bundled free-provider registry. The isolated quick reproduction checks
the unit tests and the recorded subset of deterministic research results.
The publication decision and remaining evidence are tracked in
`publication/QUALITY_GATE.md`.

The results support reporting reference frontiers on the tested hrd R,
isa O and xfer S paths. The broader C4 criterion still requires evidence
or a separately documented re-specification. `hrd` composition depth and
ISA register count are descriptive outside these validated frontier paths.
The exact-semantics intervention in EXP-033 attributes most ISA size-axis
reference failures to opcode inference on this design. Ambiguity in the
displayed examples remains observable with the true instruction set.

## Research Preview scope

The local candidate uses the reference frontier paths in E3. Each entry
fixes the other features and states the observed budgets. Diagnostic
generator parameters remain available for experiments.

| Family | Reference frontier path | Fixed parameters | Evidence |
|---|---|---|---|
| hrd v1 | R = 1..5 at B = 8 | A = 4, V = 3, D = 1 | EXP-006b, EXP-021 |
| ISA v4 | O = 2..5 at B = 24 and 48 | K = N = 3; O ≤ 3 is tutorial under RD-029 | EXP-013b, EXP-021, EXP-032 |
| xfer v2 | S = 3..5 at B = 16 and 32 | A = 2, Dd = 1 | EXP-018/019 and EXP-029 |

These paths characterize measurements on the stated reference policies and
tested cells. The public release still requires approval of its fresh history.
