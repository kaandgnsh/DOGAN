# DOGAN Measurement Protocol — v0.1 (frozen 2026-11-29)

Status: **frozen research protocol v0.1**. It is not a validated standard.
Changes require a new version file (`PROTOCOL_v0.2.md`) and an RD entry.
Every number marked *(research default)* remains subject to the sensitivity
analyses listed here. Gate evidence: `protocols/VALIDITY_CHECKLIST.md` (all
rows planned or justified), `research/methodology/M02_REVIEW.md` (no open
Critical/High), and SIM-001/002 (EXP-001/002).

Frozen from draft 0.1 + amendments §2.3, §2.4, §4b and the RV-1/3/4 text.

## 1. Objects

- **System** S = (model M, harness H, category C). C is one of Core, Agent,
  Adaptive, Collaborative or Frontier (directive §15). Results from different
  C are never pooled.
- **Generator family** G, with declared parameter space Θ_G. A difficulty
  vector d ∈ Θ_G (for example: number of hidden rules, rule interaction depth,
  observation noise, required experiment count).
- **Instance** x ~ G(d, seed). Every instance carries a **certificate**: it is
  solvable, and an optimal value or bounds are given where applicable. The
  certificate is produced by an exact solver, exhaustive search, or a
  construction-time guarantee.
- **Budget** B = (max interaction steps, max output tokens, max wall-clock,
  tools allowed). The budget is enforced by the harness. Usage is logged, not
  trusted from the system.
- **Outcome** Y ∈ {0, 1} (verified success). Optional quality q ∈ [0, 1]
  relative to a certified optimum or bound.

## 2. Primary estimand

For a fixed (S, G, B), the **success function** is

    P_S(d, B) = Pr[ Y = 1 | S, x ~ G(d, ·), B ]

It is modelled per family by a hierarchical psychometric model:

    logit P = α_S,B − Σ_j β_j · φ_j(d) + u_structure,    u ~ N(0, σ²)

- φ_j are monotone transforms of the declared difficulty parameters. Their
  form is chosen on calibration data, never on test data.
- u_structure is a random effect for instances that share a hidden structure
  (the clustering correction).
- β is estimated on calibration runs of *reference agents*, not of the system
  under test. The reference agents include **budget-truncated** search and
  eliminator variants, so that reference success spans (0, 1) over Θ_G and β
  is identifiable (M02 review RV-1). This anchors the scale independently of the tested system. It
  is the explanatory-IRT / LLTM idea, and its literature must be reviewed
  before M03.

**Marginal vs conditional (RV-3).** The primary estimand is the *marginal*
success function: the probability for a fresh item from the family,
averaged over hidden structures. The frontier at u = 0 is reported only
together with σ².

**Runs (RV-4).** Each item gets one run by default. A random subsample gets
r ≥ 2 runs to estimate run-level variance. The resampling order is family →
structure → item → run.

**Capacity frontier at level τ** along a 1-D difficulty path d(t):

    t*_τ(S, B) = sup { t : P_S(d(t), B) ≥ τ }

It is reported with a 95% interval from the posterior or from a parametric
bootstrap. τ = 0.8 *(research default)*. The sensitivity set is
τ ∈ {0.5, 0.7, 0.8, 0.9}.

### 2.1 Why not the directive's raw LCB rule

"Highest d where the one-sided 95% LCB ≥ 0.8" makes the frontier grow with
n. Clopper–Pearson needs 14/14, 28/30, 45/50 or 87/100 successes to certify
0.8. A system with true p = 0.9 is certified with probability 0.12 at n = 20,
0.41 at n = 30, 0.62 at n = 50 and 0.88 at n = 100. Capacity would then
depend on how long we tested. The rule is kept only as a secondary, clearly
labelled **certified frontier** with a protocol-fixed n (for example n = 50
*(research default)*) so that it is comparable across systems.

### 2.2 Monotonicity check (instrument validity)

The model assumes that P decreases in each φ_j. This is tested on reference
agents in M08. A family whose success is non-monotone in a declared parameter
is a **failed instrument** until the parameter is re-specified.

### 2.3 Amalgamation null model (added 2026-11-28, from ADeLe §2.1)

Before a structural parameter φ_j may count as a capability demand, the
model must beat the **per-step reliability null**

    P_null(x) = (1 − ε_S)^{n(x)}

where n(x) is the certified minimum number of required steps (actions,
experiments or instructions) for instance x and ε_S is fitted per system.
The comparison uses held-out log-loss and is reported per family. If the
null is not beaten, the family's frontier is reported as a *reliability
horizon*, not as a capability frontier.

### 2.4 Item-sampling variance (added 2026-11-28, from METR §3.2)

METR finds per-model horizon uncertainty dominated by item sampling at equal
difficulty. Generators allow fresh items at any d, so the structure-level
variance σ² is estimated directly and reduced by sampling. Report σ² per
family, and report how frontier interval width shrinks with items per cell
(simulation in M09).

## 3. Secondary estimands

| Quantity | Definition | Notes |
|---|---|---|
| Generalisation gap Δ_L | t*(L-seed) − t*(L) for L ∈ {skin, structure, generator} | the C2 hierarchy |
| Learning gain | t*(A: k experience) − t*(B: k placebo), paired, equal B | H3. Placebo validity: t*(B) ≈ t*(0 experience) |
| Budget elasticity | ∂t*/∂log B, estimated across ≥ 3 budgets | H4/H6. Separates compute from capability |
| Sample efficiency | experiments or steps used until verified success, at fixed d | reported with censoring at the budget |
| Intervention efficiency | information gain per experiment vs a Bayesian-optimal-design reference with the same information state | never compared to a full-information oracle |
| Calibration error | ECE/Brier of the system's pre-verification success probability | D11. Only if elicited before verification |
| Solution quality | q relative to a certified optimum; if the optimum is unknown, the gap to the best known bound, labelled as such | no fake optima |

## 4. Reference systems (required in every family)

1. Random policy (negative control). It must sit near the bottom of the scale.
2. Simple heuristic.
3. Classical search (BFS/DFS/MCTS as applicable) under the same budget B.
4. Exact solver with full information: the **oracle**. It is used only to
   certify instances and as an upper reference. It never enters regret
   against a partially observing system.
5. Information-matched optimal or strong policy (for example a Bayesian
   hypothesis-elimination agent that sees the same observations). This is the
   fair regret reference.

**Discriminant-validity gate.** A family passes only if frontiers order the
references 1 < 2 < 3 ≤ 5 with non-overlapping 95% intervals. Otherwise the
family does not measure what it claims (directive §23).

## 4b. Sampling design (from SIM-001/002)

- **One fresh hidden structure per item** by default (RD-018).
- **Orthogonal feature sampling** (RD-019). Difficulty features, notably
  step count and compositional depth, are sampled independently within the
  declared ranges. The generator must expose them separately.
- Interval label until SIM-003 resolves RV-2: "nominal 95%, simulated
  coverage ≈ 0.92 (SIM-002)".

## 5. Statistics

- Intervals: posterior intervals from the hierarchical model; exact
  Clopper–Pearson for per-cell rates; no CLT intervals for cells with
  n < 100 (Bowyer et al.).
- Adaptive search over d: anytime-valid betting confidence sequences
  (Waudby-Smith & Ramdas). Alternatively, adaptive exploration followed by a
  fresh, pre-registered confirmation sample at the selected d (sample
  splitting). The second option is simpler and is the default for v0.1.
- Clustering: hierarchical bootstrap with structure, then seed.
- Multiple comparisons: Holm across the pre-registered hypothesis family.
- Model ranking: a rank is reported only if pairwise difference intervals
  exclude 0. Otherwise ranks are tied.
- Pilot-based sample sizes: the variance components (σ², β) estimated in M08
  determine n for M11. No n is fixed before the pilot.

## 6. Reporting rules

- Unmeasured means `NOT_TESTED`. Measured but unidentifiable means `UNKNOWN`.
  Neither is ever 0.
- Every number carries (protocol version, generator version + hash, harness
  version, budget, category, split level, n, interval).
- No cross-family scalar without a linking study. No human-normalised scale.
- An optional composite is allowed only with published weights, task
  distribution, interval and a "not a universal measure" label.

## 7. Open questions for M02/M03

1. Is a 1-D path d(t) through Θ_G acceptable, or must the frontier be a
   surface? (The default is a declared path per family plus a surface on
   calibration data.)
2. Is calibrating β on reference agents valid when LLMs fail for different
   reasons than search agents (for example format errors)? Format errors must
   be separated: log `INVALID_ACTION` separately from wrong answers.
3. How should API hidden reasoning tokens be accounted for in B? (Use the
   provider-reported usage; mark the result unverifiable if usage is not
   reported.)
