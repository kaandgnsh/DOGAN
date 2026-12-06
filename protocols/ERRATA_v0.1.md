# Errata and amendments to PROTOCOL_v0.1 (append-only)

`PROTOCOL_v0.1.md` is frozen (RD-020, SHA-256
286fa8a03030beb77c85560e51e243759308cbe174ea4e70bd783e096465d738) and is
never edited. Amendments are listed here and are folded into v0.2.

| # | Date | Section | Amendment | Source |
|---|---|---|---|---|
| E1 | 2026-11-29 | §4 discriminant-validity gate | Replace the requirement "1 < 2 < 3 ≤ 5 with non-overlapping 95% intervals" with: random < the strongest information-matched reference (non-overlapping 95% CIs), **and** monotone success within each parametric reference ladder. A total order across heterogeneous heuristics is not required | RD-022, EXP-003b |
| E2 | 2026-11-29 | §2 calibration | A feature whose effect on all reference agents is null (for example hrd's D) is not calibrated on references. Its slope is estimated per system and the feature is reported as diagnostic | RD-021, EXP-003 |
| E3 | 2026-12-06 | §2.2 structural monotonicity | For the Research Preview, apply C4 to the reference frontier axes and tested budgets in the scope table below. Other generator features and cells are exploratory. Broader C4 remains a research criterion | RD-044, M05 report |

## Research Preview scope

| Family | Frontier axis | Fixed features | Tested budgets | Evidence |
|---|---|---|---|---|
| hrd v1 | R = 1..5 | A = 4, V = 3, D = 1 | 8 | EXP-006b, EXP-021 |
| ISA v4 | O = 2..5 | K = N = 3 | 24, 48 | EXP-013b, EXP-021, EXP-032 |
| xfer v2 | S = 3..5 | A = 2, Dd = 1 | 16, 32 | EXP-018/019, EXP-029 |

The ISA O = 2 and 3 cells are tutorial cells under RD-029. The published
reference evidence describes these generator versions, feature settings and
budgets. Generator parameters remain accessible for exploratory experiments.
Open questions about unvalidated axes and model generalisation remain in
the research program. This amendment does not authorize publication.
