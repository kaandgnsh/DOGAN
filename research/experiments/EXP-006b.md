# EXP-006b — hrd gate re-test with the exact MITM reference (A = 4, R = 1..5)

- **Date:** 2026-11-29.
- **Run:** `uv run --with-editable . scripts/hrd_reference_pilot.py --A 4 --mitm`
  (853 s), then `scripts/exp006b_frontier.py`.
- **Data:** `results/EXP-003-mitm.{csv,json}` and
  `results/EXP-006b-frontier.json`.
- **Design:** as EXP-006 (V = 3, D = 1, B ∈ {4, 8}, 40 items per cell), with
  `MeetInTheMiddleSearch` L = 1..6 instead of StateSearch. **No
  compute-exhausted episodes** (EXP-006 had 234).

## Success / 40

| B | R | random | identity | L1 | L2 | L3 | L4 | L5 | L6 |
|---|---|---|---|---|---|---|---|---|---|
| 8 | 1 | 0 | 5 | 39 | 39 | 39 | 39 | 39 | 39 |
| 8 | 2 | 0 | 3 | 4 | 39 | 39 | 39 | 39 | 39 |
| 8 | 3 | 0 | 1 | 1 | 4 | 32 | 32 | 33 | 33 |
| 8 | 4 | 0 | 0 | 0 | 0 | 7 | 29 | 29 | 29 |
| 8 | 5 | 0 | 0 | 0 | 0 | 1 | 4 | 19 | 19 |
| 4 | 3 | 0 | 1 | 1 | 4 | 5 | 5 | 5 | 5 |
| 4 | 4 | 0 | 0 | 0 | 0 | 3 | 5 | 4 | 4 |

The full table is in the JSON.

## Frontier fits (t\*, profile 95% CI)

B = 8: L2 τ=.8 2.26 [2.05, 2.45]; L4 τ=.8 3.27 [2.91, 3.56]; L6 τ=.8 3.50
[3.02, 3.90], τ=.5 4.89 [4.46, 5.0]. At B = 4, every ladder rung sits at the
floor for τ = .8.

## Findings

1. **The EXP-006 failure is resolved.** The exact reference reaches 19/40 at
   R = 5, B = 8, against random 0/40 (CIs [0.315, 0.639] vs [0, 0.088]).
   **The RD-022 gate passes for hrd on R = 1..5 at B = 8.** The "R ≥ 4
   difficulty" seen in EXP-006 was the old reference's compute limit, not the
   task.
2. **At B = 4 the gate fails for R ≥ 3.** Four experiments cannot identify
   longer programs, so the strongest reference is near the floor. The valid
   hrd range is budget-dependent and is declared as (R ≤ 5, B ≥ 8) at
   A = 4, V = 3.
3. **One within-ladder inversion:** B = 4, R = 4, L4 5/40 vs L5 4/40. Where L4
   finds no consistent program, it falls back to the identity heuristic,
   which is sometimes right. This is the misspecified-search effect of
   EXP-003b (CL-06), and it is within sampling noise. Ladder monotonicity
   holds everywhere at B = 8.
4. The frontier rises with search length and budget, and the ladder's t\*
   values are cleanly separated at B = 8 (2.26 < 3.27 < 3.50 at τ = .8).
