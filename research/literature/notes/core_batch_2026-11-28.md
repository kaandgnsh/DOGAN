# Reading notes — core works, targeted full-text checks (2026-11-28)

Depth legend: **full-text (targeted)** means the relevant sections were read
or the specific claims DOGAN relies on were located in the text and checked.
It does not mean every page was read.

## Reasoning Gym (`stojanovski2025rg`), §1–§2 read
- 100+ generators, each with a verifier. The design principles are
  algorithmic verifiability, large solution spaces and parametric difficulty
  control.
- **Parameters are explicitly split into difficulty, structural and
  stylistic** (§2). DOGAN's seed/skin/structure split mirrors this, so it is
  prior art for the parameter taxonomy. DOGAN's skin split corresponds to
  their "stylistic" parameters.
- Evaluation compares discrete easy and hard configurations ("sharp
  performance cliffs"). Results are reported as score drops, with **no
  frontier fitting, no per-instance solvability certificate beyond the
  verifier, and single-turn tasks only.** The focus is training (RLVR).
- Lesson: DOGAN could wrap Reasoning Gym generators as an extra
  single-turn family later. That would be cheap and a useful external
  comparison.

## Burnell et al. (`burnell2023structure`), §2–§3.2 read
- 29 HELM models, 27 tasks; 3-factor EFA by the Hull method.
- **Fit is poor:** CFI = 0.70, TLI = 0.61, RMSEA = 0.26. The authors attribute
  this to the small sample. Mean inter-task correlation is r = 0.56.
- Consequence: even about 30 systems give unstable factor solutions. F4 holds
  in a stronger form. H5 requires far more than 20 systems, or it must use
  non-populational methods (ADeLe-style) instead of factor analysis. H5 was
  reworded in HYPOTHESES (2026-11-28).

## Kapoor et al. (`kapoor2024agents`), §2 and §5 read
- Cost-accuracy Pareto frontier (convex hull) for agents.
- **§5, Table 1: the appropriate holdout depends on the intended generality.**
  Distribution-specific benchmarks need held-out samples, task-specific ones
  need OOD samples, domain-general ones need held-out tasks, and fully general
  ones need held-out domains. Only 1/8 domain-general and 0/2 general
  benchmarks had appropriate holdouts.
- **Consequence: the "holdout hierarchy" idea in C2 is prior art in principle
  (Kapoor; Kirk et al.).** What remains for DOGAN is reporting a *frontier at
  each level* and the *gap between levels* as the primary output. This is a
  measurement contribution, not a conceptual one. NOVELTY C2 was rewritten.

## Legg & Hutter (`legg2007universal`)
- Checked: Υ(π) := Σ_µ 2^(−K(µ)) V_µ^π over the environment class E, with
  Occam weighting by 2^(−K(µ)) (text around the definition section).
  LITERATURE_REVIEW §1.1 is accurate.

## Leike & Hutter (`leike2015bad`)
- Checked in the abstract and §1: "Legg-Hutter intelligence and thus balanced
  Pareto optimality is entirely subjective"; "every policy is Pareto optimal
  in the class of all computable environments". Accurate as cited.

## Chollet (`chollet2019measure`)
- Checked: "The intelligence of a system is a measure of its
  skill-acquisition efficiency over a scope of tasks, with respect to priors,
  experience, and generalization difficulty." The "developer-aware
  generalization difficulty" framing is also present. Accurate as cited.

## Miller (`miller2024errorbars`)
- Checked: clustered standard errors when questions come in related groups.
  Report the cluster count next to the question count. Adopt both.

## Waudby-Smith & Ramdas (`waudby2020betting`)
- Checked: time-uniform confidence sequences valid at arbitrary stopping
  times (Lemma 3 context; e-process discussion). Accurate as cited.

## Hernández-Orallo & Dowe (`hernandez2010anytime`)
- **Full text not obtained.** The publisher PDF is marked bronze open access,
  but automated download was not possible from this environment. It remains
  at `abstract+prior`. Action for the founder: download the PDF manually
  (doi:10.1016/j.artint.2010.09.006) into `research/literature/private/`
  (gitignored) so it can be read.
