# Open Questions

| ID | Question | Blocks | Notes |
|---|---|---|---|
| OQ-1 | Does explanatory IRT (LLTM-style item-feature models) already provide C1's machinery? How much is new? | M03 | **answered 2026-11-28:** yes in principle (Embretson CDS 1998/1999, LLTM, explanatory IRT). What is new is the transplant to machines with exact demands, certificates and reference-agent calibration (RD-013) |
| OQ-2 | Is calibrating difficulty weights β on non-LLM reference agents valid for LLMs? | M08 | **partly answered (EXP-003):** for hrd, D does not affect reference search, so β_D cannot come from references (RD-021). Still open for R, B |
| OQ-3 | How can format or invalid-action failures be separated from capability failures? | M05 | log `INVALID_ACTION` separately; report the rate |
| OQ-4 | Where do ≥ 20 evaluated systems come from (F4/R1)? | M12 | **budget decided: 0 (RD-035).** Sources: free tiers (≈ 5–8 models), local models, volunteers, research-credit programmes (drafts in publication/). Below 20 systems, H7 is pilot-only |
| OQ-5 | Is a 1-D difficulty path enough, or are frontier surfaces required? | M03 | protocol §7 |
| OQ-6 | Which harness should DOGAN interoperate with (Inspect AI vs OpenAI Evals)? | M07 | read both codebases |
| OQ-7 | Should U06 come back with a distinct angle (for example causal transfer across families)? | M14 | RD-011 |
| OQ-9 | ARC-AGI-3 treats "single mechanic scaled in size" as an anti-pattern. Do DOGAN size-type parameters carry signal beyond the amalgamation null? | M08 | protocol §2.3; MVP-A must include compositional-depth parameters |
| OQ-10 | Can ADeLe's rubric annotation be run locally (it used GPT-4o) for the H7 head-to-head without a cloud API? | M12 | try a local model as annotator and report agreement against a small human-checked subset; otherwise needs approval for an API |
| OQ-11 | hrd: the exact minimum number of distinguishing experiments is intractable for large R. Is the exhaustive upper bound V^A plus exact small-cell values enough as a difficulty certificate? | M06 | compute exact values for R ≤ 2 by consistent-program enumeration; compare with fitted β |
| OQ-12 | isa: should the number of shown examples be a declared difficulty feature? EXP-013b shows that example underdetermination, not budget, limits an information-matched learner at O ≥ 3 | M14 | candidate isa v5 feature |
| OQ-8 | Deferred universes: U02, U03 (Lean is not installed), U04, U08, U09, U11, U12 | M14 | each needs a verifier story before inclusion |
