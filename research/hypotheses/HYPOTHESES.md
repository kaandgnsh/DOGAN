# Hypotheses H1–H10: critique and falsification plan (M02 draft, v0.1)

Each hypothesis is restated so that it can be falsified. The founding wording
is kept in quotes where it changed. The fields are: test, control, acceptance
criterion, alternative explanations, failure condition and **testability on
current resources** (two local LLMs plus classical agents, no cloud budget).

Statistical conventions (see `../protocols/PROTOCOL_v0.1.md`):
- α = 0.05.
- Holm correction across H1–H10.
- Clustering at the structure level.
- All thresholds are pre-registered before M11 data are seen.

---

### H1 — Dynamic, human-reference-free evaluation measures different abilities than static benchmarks
- **Critique.** As worded, it is nearly unfalsifiable, because "different"
  always holds a little. **Restated:** DOGAN frontiers explain variance in
  held-out-task success that is *not* explained by a public static-benchmark
  composite (incremental R² > 0).
- **Test.** Regress held-out success on static scores, then add DOGAN frontiers.
- **Control.** Static benchmark composite only.
- **Accept if** ΔR² > 0 with CI excluding 0 across ≥ 20 systems.
- **Alternatives.** DOGAN measures only format or interaction skill.
- **Fail if** ΔR² CI includes 0.
- **Testable now:** no. It needs ≥ 20 systems (F4).

### H2 — New instances are not enough; new problem families are needed
- **Restated:** the frontier on held-out *generators* is lower than on
  held-out *seeds* of seen generators (generalisation gap > 0), beyond what
  surface re-skinning explains.
- **Test.** Run the same system at split levels L-seed, L-skin (symbol
  renaming), L-structure and L-generator.
- **Control.** L-skin isolates surface novelty.
- **Accept if** gap(L-generator) − gap(L-skin) > 0 with CI excluding 0 for a
  majority of systems.
- **Alternatives.** Held-out generators are simply harder at equal declared
  parameters (difficulty mis-specified). Mitigate by matching certified solver
  effort.
- **Fail if** no gap, or the gap vanishes after solver-effort matching.
- **Testable now:** partially. It works with 2 LLMs plus learning agents, as a
  within-system test.

### H3 — Learning and transfer can be partly separated from prior knowledge
- **Test.** Paired A/B with the same model, prompt and budget. A gets k
  experience episodes from family F. B gets k placebo episodes from an
  unrelated family F′. Evaluate both on held-out F instances.
- **Accept if** learning gain = frontier(A) − frontier(B) > 0 and B ≈
  zero-experience baseline (placebo check).
- **Alternatives.** A gains from format familiarity only. Control with an F′
  that shares the interface but not the rules.
- **Fail if** gain ≤ 0, or the placebo also gains as much (then the gain is
  interface familiarity).
- **Testable now:** yes (in-context learning only).

### H4 — Structural difficulty plus budget gives more information than success rate
- **Restated:** frontier d\*(B) predicts success on new instances at new
  (d, B) better than a single aggregate success rate. Measure with log-loss on
  held-out instances. **It must also beat the per-step reliability null
  (protocol §2.3)**, which is the stronger baseline.
- **Accept if** the log-loss improvement CI excludes 0.
- **Fail if** aggregate success rate is as predictive.
- **Testable now:** yes, within-system, out-of-sample.

### H5 — Ability dimensions should not be averaged into one number
- **Critique.** Normative ("should not") rather than empirical. **Restated:**
  the system × task matrix needs > 1 latent factor (parallel analysis), *and*
  rank orders of systems differ across factors.
- **Fail if** one factor explains the data (then a single score is defensible
  and must be reported as such).
- **Testable now:** no (F4). Burnell et al. obtained poor fit (CFI 0.70) with
  29 models. **Revised plan (RD-015):** test separability non-populationally.
  Within each system, check whether frontiers on different families are
  predictable from each other at instance level (cross-family transfer of the
  fitted demand model). Factor analysis only if ≥ 50 systems become
  available.

### H6 — The same model shows different profiles under different budgets and harnesses
- **Accept if** frontier differences across budgets or harnesses exceed
  test-retest noise (CI on difference excludes 0).
- **Alternatives.** Differences driven by context truncation, not by
  capability. Log truncation events.
- **Testable now:** yes.

### H7 — Profiles predict success on tasks outside DOGAN
- **Main external-validity test.** Compare predictors: DOGAN frontiers,
  aggregate accuracy, instance size, ADeLe-style rubric demands.
- **Accept if** DOGAN beats each baseline in held-out log-loss, with CI.
- **Fail if** not. This is the single most important result. Report it
  either way.
- **Sharpened (2026-11-28):** the critical comparison is computed generator
  demands vs ADeLe-style rubric demands **on the same DOGAN items**, using
  ADeLe's own metrics (AUROC, ECE) plus log-loss, with a generator-OOD
  holdout. This part is within-system and testable on local models; the
  cross-model part is not.
- **Testable now:** only weakly (few systems). Within-system instance-level
  prediction is possible now.

### H8 — Transfer of abstract principles is stronger evidence than task solving
- **Critique.** "Stronger evidence of general intelligence" is not measurable
  directly. **Restated:** cross-family transfer gain (MVP-B) predicts H7
  external success better than within-family frontier does.
- **Testable now:** no (needs H7 infrastructure and many systems).

### H9 — Verifiers allow scientific evaluation when the designer does not know the solution
- **Restated:** for a problem class with a sound verifier but unknown optima,
  DOGAN can (a) score candidates without false positives on an adversarial
  test set of invalid candidates and (b) rank systems consistently with
  known-optimum subsets.
- **Fail if** verifier false-positive rate > 0 on adversarial candidates, or
  rank disagreement.
- **Testable now:** yes, for MVP-C (program-size/runtime records on generated
  ISAs, verified by execution on hidden tests plus exhaustive small-input
  checks).

### H10 — Versions can be equated
- **Test.** Anchor-seed design: v(n+1) includes fixed anchor instances from
  v(n). Link frontiers by IRT linking.
- **Fail if** anchor-based linking error exceeds test-retest error.
- **Testable now:** not before two protocol versions exist (M13+).

---

## Summary

| H | Testable with current resources | Milestone |
|---|---|---|
| H1 | no | M12 |
| H2 | partially (within-system) | M08–M11 |
| H3 | yes (in-context) | M11 |
| H4 | yes | M09–M11 |
| H5 | no | M12 |
| H6 | yes | M11 |
| H7 | weakly | M12 |
| H8 | no | M12+ |
| H9 | yes (MVP-C) | M05–M11 |
| H10 | no | M13+ |
