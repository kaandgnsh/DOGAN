# DOGAN Theory — M02 draft 0.1 (2026-11-28)

This document answers the questions in directive §5 with definitions DOGAN
can compute. It deliberately claims less than the directive. Sections marked
**Position** are design commitments. Sections marked **Open** are not
settled.

## 1. Operational definition

The directive's starting definition is: "the capacity to discover the rules
of unknown structures, produce new knowledge, transfer skills and reach
verifiable goals under limited resources and incomplete information". It is
an acceptable *target concept* but not a measurable quantity. DOGAN replaces
it with a family of measurable quantities:

> For a system S, a declared generator family G with difficulty space Θ_G, a
> declared budget B and a holdout level L, the **capability of S on (G, B, L)**
> is the function d ↦ P_S(d, B, L), the probability of a verified success on
> a fresh instance of G at difficulty d, under B, at level L. Its summary is the
> frontier t*_τ (protocol §2).

"Machine intelligence" in DOGAN reports means only **the collection of these
functions over the declared families**, never an absolute property of S.
This is forced by No Free Lunch (`wolpert1997nfl`) and by the reference-machine
dependence of universal measures (`leike2015bad`).

## 2. Answers to the directive's §5 questions

**Q1. Can general intelligence be measured completely?** No. Legg–Hutter
Υ is incomputable, and even its definition depends on the reference machine.
Any finite test samples a finite set of families, so it identifies capability
only on those families. **Position:** DOGAN reports per-family profiles and
treats breadth (the number and distinctness of families) as a separately
reported quantity, not as part of a score.

**Q2. What can a finite benchmark not measure?** Behaviour outside its
families. Capabilities whose verification is not computable, such as
open-ended creativity without a verifier. Capabilities beyond the certifiable
range of difficulty, where DOGAN can only give lower bounds (§5). And
long-run learning beyond the session budget. Each is reported as
`NOT_TESTED`, never as 0.

**Q3. How can intelligence, knowledge and compute be separated?**
- *Knowledge.* Generated items have no corpus presence, so instance-level
  knowledge is controlled by construction. Generic knowledge, such as how to
  run hypothesis elimination, is **not** removed, and DOGAN does not try to
  remove it: using general knowledge is part of capability. What DOGAN
  controls is *task-specific* knowledge, through the skin, structure and
  generator holdouts.
- *Compute.* A capability is always indexed by B. "Better algorithm" vs
  "more compute" is defined by comparing frontiers **at equal B** (dominance)
  and by budget elasticity ∂t*/∂log B. System S₁ is more capable than S₂ on
  (G, L) at budget B iff t*(S₁, B) > t*(S₂, B) with the interval excluding 0.
  If S₁ needs 10× the budget to match S₂, the frontier curves show it
  directly.

**Q4. How can a model and its agent system be separated?** By definition S =
(M, H, C). DOGAN does not estimate "the model alone", because a model never
acts without some harness. It reports **harness contrasts**: t*(M, H₁) −
t*(M, H₂) at equal B. The Core category uses a fixed minimal harness, as
ARC-AGI-3 does with one fixed system prompt and no tools; this gives a
comparable reference H₀ across models. ARC-AGI-3's 0%→97% harness effect on
one environment shows that these contrasts can dominate model differences.

**Q5. How can memorisation and learning from experience be separated?**
Paired design (protocol §3, H3). Learning gain is t*(k experience) −
t*(k placebo) at equal B and equal context length, with the same model and
seed set. Memorisation of the *instance* is excluded by fresh generation.
Memorisation of the *generator* is tested by the generator-level holdout.

**Q6. How can random search and effective exploration be separated?** Each
instance carries a random-policy success certificate P_win(random | B)
(MVP criterion 7). Each family also has an information-matched Bayesian
eliminator as a reference. Exploration efficiency is reported as the
experiments used relative to the eliminator's expected count, at equal
information. A system at random-policy level gets frontier ≈ the random
agent's frontier. The discriminant-validity gate requires these to be
separable.

**Q7. How can success and efficiency be reported separately?** Success is
P_S(d, B). Efficiency is reported as separate quantities: the sample
efficiency distribution (experiments or actions to success, censored at B),
tokens and wall-clock used, and the budget-elasticity curve. They are never
multiplied into one score. ARC-AGI-3 merges them into RHAE; DOGAN
deliberately does not.

**Q8. How much does the measurement depend on the test environment?**
Completely, by Q1. The dependence is made visible, not removed: every number
carries (G, version, L, B). Robustness checks cover the observation encoding
(text grid vs JSON), the skin and the prompt template. Variance across these
is reported as a measurement-uncertainty component.

**Q9. What biases does the task distribution introduce?** The designer's
choice of families and parameter ranges. The mitigations are partial:
- publish Θ_G and the sampling distribution;
- the MDL distinctness test for held-out generators;
- external contributions of new families (M14/M21);
- reporting per family, never pooled.

**Open:** there is no known way to make family selection "neutral". DOGAN
states this as a permanent limitation.

**Q10. What about observationally indistinguishable systems?** Two systems
with identical behaviour on all tested items receive identical profiles.
DOGAN measures behaviour, not mechanism, and makes no claim to distinguish
them. If two systems differ only outside the tested families, the difference
is `NOT_TESTED`.

## 3. Formal objects

- **Generator family.** G = (Θ_G, sample: Θ_G × Seed → Instance, certify,
  verify). certify(x) returns (solvable, n_min(x), opt(x) or bounds,
  P_win(random | B)). verify(x, transcript) ∈ {success, fail,
  invalid-interface} is deterministic.
- **Difficulty features.** φ(d) ∈ ℝᵏ. Each feature has a declared monotone
  direction. *Size-type* features (counts) and *composition-type* features
  (interaction depth, number of mechanics) are distinguished explicitly
  (OQ-9).
- **Calibration.** β is estimated on the reference agents' data only
  (random, heuristic, search, eliminator). The tested system's data never
  changes β. This is the non-populational property, after ADeLe §2.2: a
  system's frontier does not change when other systems are added.
- **System model.** logit P_S(x) = α_S,B,L − βᵀφ(d(x)) + u_struct(x), with
  u ~ N(0, σ²_S).
- **Null models** that every claim must beat:
  - N0: a constant success rate per system (accuracy);
  - N1: per-step reliability (1 − ε_S)^{n_min(x)} (amalgamation);
  - N2: raw size only (number of objects, program length).

## 4. What "structural novelty" means operationally

Structural novelty is a property of the generator split, not of single
items. Level ordering: seed ⊂ skin ⊂ structure ⊂ generator. For the
generator level, distinctness is certified by the MDL proxy (MVP criterion
8). A claim of "structural generalisation" requires frontier(L-generator)
to be estimated with an interval. "Same problem, different numbers or
colours" is by definition the seed or skin level and is never reported as
structural generalisation (directive §6, Genelleme).

## 5. Open-endedness without saturation, stated precisely

DOGAN is open-ended on a family G iff Θ_G admits instances with
P_eliminator(success) < τ at every budget, *and* those instances can still
be certified. Certification cost grows with d. Beyond the largest certifiable
d_max:
- the frontier is reported as "≥ d_max" (a lower bound);
- the family must be extended with a cheaper certificate (for example a
  planted solution) or retired.

This is the honest version of "never saturates": **saturation is detected and
reported, not prevented by assumption.**

## 6. Theoretical risks (for reviewer mode)

1. *β transfer.* β calibrated on search agents may misorder difficulty for
   LLMs (OQ-2). Test: rank correlation between the β-predicted difficulty and
   the LLM empirical difficulty. If ρ is low, β must be fitted per system
   class, which weakens non-populationality.
2. *Monotonicity.* Planted-solution generators can create easy outliers at
   high d. Hence the random effect u_struct and the monotonicity gate.
3. *Interface confound.* For LLMs, the "invalid-interface" outcome may
   dominate at low d. It is a separate outcome and never counted as a
   capability failure without a sensitivity analysis.
4. *Budget comparability.* Hidden reasoning tokens make B uncomparable across
   providers. The Core category for local models logs exact tokens; API
   results are marked "budget partially observed".
