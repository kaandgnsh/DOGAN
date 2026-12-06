# Claim → Evidence Map (paper draft input)

Every empirical claim the paper may make has an ID, a status and its
evidence in `EXPERIMENT_REGISTRY.md`. Claims with status `not supported`
must not appear in the paper, or must appear only as open questions.

Status values: `supported` (evidence exists, limits stated), `partial`,
`not supported`, `refuted`.

| ID | Claim | Status | Evidence | Limits to state |
|---|---|---|---|---|
| CL-01 | The directive's LCB-threshold capacity rule is sample-size dependent; a fitted psychometric frontier is unbiased | supported | EXP-000, EXP-001 (SIM-001 A) | simulated agents |
| CL-02 | Interval coverage for t\* is below nominal when items share hidden structure; one fresh structure per item plus profile-likelihood intervals reaches nominal coverage | supported | EXP-001 B, EXP-002 B2, SIM-003 | simulated logistic-normal agents; small positive point bias (+0.03) |
| CL-03 | The amalgamation (per-step reliability) null is identifiable when step count and composition depth are sampled orthogonally | supported | EXP-001 C, EXP-002 C2 | simulated agents |
| CL-04 | hrd discriminates reference agents; with the exact MITM reference the gate holds on R = 1..5 at B = 8 | supported | EXP-003, EXP-003b, EXP-006, EXP-006b | A = 4, V = 3, D = 1; fails at B = 4 for R ≥ 3 |
| CL-05 | hrd composition depth D does not affect search-based references, so its weight cannot be calibrated on references | supported | EXP-003, EXP-006 | holds for search references only |
| CL-06 | Heterogeneous reference heuristics have no fixed total order (misspecified Occam can fall below identity) | supported | EXP-003b | one family |
| CL-07 | isa difficulty follows the certified optimum, not the planted program length; the reference gate holds on O = 2..5 (isa v4) | supported | EXP-007, EXP-008, EXP-013b | K = 3, N = 3 |
| CL-08 | Single-target isa and 5-query xfer fail the random-guess bound (criterion 7); multi-target / 9-query versions are needed | supported | EXP-010 | Monte-Carlo component for isa lengths 4–5 |
| CL-09 | The xfer H3 machinery separates matched experience from placebo on the same test instance; a wrong prior has a measurable budget-dependent cost | supported | EXP-009 | reference agents only |
| CL-10 | Small local open-weight LLMs are at the floor on hrd, below the identity heuristic per query | supported | EXP-004 | two community fine-tunes, Core category, reasoning off |
| CL-11 | Reasoning mode changes hrd outcomes (H6) | not supported | EXP-004t (n = 3, net 0) | needs n ≥ 30 per condition |
| CL-12 | DOGAN frontiers predict held-out success better than accuracy, size and rubric demands (H7) | not supported | — | needs ≥ 20 systems and an ADeLe head-to-head (OQ-4, OQ-10) |
| CL-13 | Generalisation gaps across seed / skin / structure / generator splits (H2) | not supported | — | split primitives exist; cross-level LLM evaluation remains open |
| CL-14 | LLM learning gain under matched vs placebo experience (H3 proper) | not supported | EXP-012 (one small model: no gain, −0.45 [−1.30, 0.30] queries) | a positive H3 result needs stronger systems; this is a weak negative for one model |
| CL-15 | The H3 instrument detects transfer when it exists (references) and reports its absence for a small LLM | supported | EXP-009, EXP-012 | one LLM, n = 20 |
| CL-16 | The ISA verifier rejects the audited invalid candidates, including example-matching programs with a full-domain counterexample | supported | EXP-020, EXP-022 | fixed audit sets on ISA v4 |
| CL-17 | Masking exact optima preserves the observed order of three ISA reference configurations | supported | EXP-023 | shared candidate programs on 60 known-optimum items; top-rung intervals touch zero |
| CL-18 | The ISA reference H4 pilot does not meet the predictive acceptance criterion | supported | EXP-024 | retrospective reference experiment; intervals include zero for both baselines |
| CL-19 | The xfer v2 scratch reference passes the discriminant gate in both development seed batches at B = 16 and B = 32 on the declared path | supported | EXP-018, EXP-019, EXP-021 | five A = 2 cells; monotonicity in all structural parameters remains open |
| CL-20 | The two small local systems score 0/10 on the tested ISA v3 cell and 1/10 on the tested xfer v2 cell | supported | EXP-011, EXP-011b/c, EXP-034 | ISA prompt v4; exact intervals are wide at ten items per cell |
| CL-21 | The reference audits do not establish a stable structural order for hrd composition depth or ISA register count | supported | EXP-021, EXP-030, EXP-031 | audited reference policies and budgets; other frontier axes have separate evidence |
| CL-22 | ISA v4 meets the random-win criterion on the sampled O = 4 and O = 5 items | supported | EXP-032 | K = N = 3; ten development items; simultaneous bound for independent uniform program guesses at lengths 1–5 |
