# DOGAN Novelty Analysis (M01, v0.1)

Question asked at the end of M01: **What does DOGAN actually offer that is
scientifically new?**

Short answer: **less than the founding directive implies.** Most individual
ideas already exist. What may be new is a specific combination, and only an
experiment can show that the combination is worth having. This file says
which parts are prior art, which parts are candidate contributions, and how
each candidate can fail.

Basis: abstract-level review of 107 verified sources, plus full-text
reading of ARC-AGI-3, ADeLe (targeted), METR (targeted), Bean et al. (checklist), Reasoning
Gym, Burnell et al. and Kapoor et al. (targeted) on 2026-11-28 (`research/literature/notes/`) (see
`LITERATURE_REVIEW.md`). A full-text pass may move items from "candidate" to
"prior art". Every claim of the form "not found in prior work" below means
*not found in this pass*.

## 1. Directive ideas that are prior art

| Directive idea | Prior art | Verdict |
|---|---|---|
| Human-independent definition of machine intelligence | Legg & Hutter 2007; Hernández-Orallo 2000, 2017, 2020 | Prior art. DOGAN must not present it as new. |
| Adaptive, open-ended, generated test environments | Hernández-Orallo & Dowe 2010 (anytime test); Procgen; Reasoning Gym; DyVal | Prior art. |
| Capability as a threshold crossing on a difficulty axis | METR time horizon (human-time axis); IRT ability | Prior art for the form. The axis may differ. |
| Capability profiles that predict new-task success | ADeLe general scales 2025; measurement layouts 2023 | Prior art. It is DOGAN's main competitor for H7. |
| Ability as τ-crossing of a logistic curve on an absolute, extendable, non-populational scale | ADeLe 2025 (§2.2, full text); METR; IRT | Prior art. DOGAN's frontier is the same estimator on a different axis. |
| Generating items from design features and predicting difficulty from them | Embretson 1998/1999; LLTM (Fischer 1973); explanatory IRT; AIG | Prior art in human psychometrics. DOGAN transplants it to AI. |
| Holdout level matched to intended generality | Kapoor et al. 2024 §5; Kirk et al. 2021 | Prior art. |
| Interactive environments with hidden rules and no instructions | ARC-AGI-3 2026; WorldTest 2025; GGP lineage | Prior art. |
| Interactive causal discovery with hidden SCMs | CausaLab 2026; ACED-Bench 2026, Causal Discovery Bench 2026 | Prior art. U06 would duplicate it. |
| Program synthesis in unfamiliar languages | EsoLang-Bench 2026; PyLang 2026 | Prior art for the motivation. Generated ISAs are a variant. |
| Cost/resource-aware reporting, Pareto fronts | Kapoor et al. 2024 | Prior art. |
| Anytime-valid inference for adaptive testing | Howard et al.; Waudby-Smith & Ramdas | Existing statistics, applied. |
| Multi-axis AGI levels | Levels of AGI 2023 | Prior art. DOGAN's single L0–L9 ladder is weaker than it. |

## 2. Candidate contributions (falsifiable)

**C1 (revised 2026-11-28 after full-text reads). Generator-explained
difficulty for machine evaluation: the cognitive-design-system / LLTM
programme transplanted to AI, with exact demands, solver certificates and no
human calibration.**

The roots are prior art and must be cited as such:
- Embretson's cognitive design system (`embretson1998cds`,
  `embretson1999generating`) generates items from design features and
  predicts their difficulty with LLTM (`fischer1973lltm`, `fischer1995lltm`).
  Embretson argues for "calibrating the generating principles rather than
  individual items".
- Explanatory IRT (`deboeck2004explanatory`) and automatic item generation
  (`gierl2012aig`) develop the same idea.
- ADeLe (`zhou2025adele`) already brings a non-populational, logistic,
  τ-crossing "ability" on absolute, extendable scales to LLMs. ADeLe's
  demands, however, are *LLM-annotated from human-written rubrics*, and its
  Volume scale is defined by human completion time.
- METR uses human time (`kwa2025metr`). ARC-AGI-3 uses human calibration and
  a human-normalised, capped score (`arc2026agi3`, full text).

Candidate novelty (no prior work found in this pass that does all of it):
(a) item models are executable generators whose demand vector is *computed
exactly*, with no annotation noise;
(b) every item carries a solvability or optimality certificate;
(c) difficulty weights are calibrated on *reference agents*, not on humans or
on the tested population;
(d) items are interactive (experiment, observe, act), not only single-turn.

- *Fails if:*
  - computed structural demands predict instance success (AUROC, ECE,
    log-loss, generator-OOD) no better than ADeLe-style rubric demands
    applied to the same items;
  - they do not beat the per-step reliability ("amalgamation") null model;
  - success is not monotone in the declared parameters (test in M08).

**C2 (revised). A frontier at every holdout level.** The holdout hierarchy
itself is prior art: Kapoor et al. (`kapoor2024agents`) prescribe held-out
samples, tasks or domains according to intended generality, Kirk et al. give
the taxonomy for RL, and Reasoning Gym splits difficulty, structural and
stylistic parameters. The remaining candidate is *measurement*: report a
capacity frontier per level (seed, skin, structure, generator) and the
*frontier gap* between levels as a primary output, with distinctness of
held-out generators certified by an MDL-style test (adapted from ARC-AGI-3
§3.4) rather than by designer judgement.

- *Fails if:* frontiers do not differ across split levels for any tested
  system, or if the differences are explained by surface features (skin)
  rather than structure.

**C3. Resource-conditioned frontier curves.** The output is d\*(B), the
capacity frontier as a function of the budget (tokens, interaction steps,
wall-clock), with a paired-design estimate of "learning gain at matched
budget". This separates "more compute" from "better learner" (H4, H6).
Kapoor et al. report cost-accuracy fronts for fixed tasks. The frontier over
difficulty × budget is the candidate addition.

- *Fails if:* d\*(B) is flat or noise-dominated for all tested models at
  affordable budgets, or if budget accounting cannot be made comparable across
  model families (for example hidden reasoning tokens on APIs).

**C4. An integrity-first evaluation design.** Mandatory positive and negative
controls (random agent, heuristic, exact solver), commit-reveal of private
seeds, and an append-only signed run log, all as acceptance gates. The
individual parts are good practice. The contribution is methodological
packaging, not science. It should be described as such.

## 3. What is *not* a contribution and must not be claimed

- A universal or complete measure of intelligence. NFL, Leike & Hutter and
  Hibbard rule out a prior-free version. DOGAN measures capability *relative
  to declared generator families*.
- "Human-independent" in the strong sense. Humans still choose the generator
  families, the difficulty parameters and what counts as success. The defensible
  claim is: **no human performance is used to scale, normalise or cap
  difficulty.**
- 15 separable intelligence dimensions. This is not supported until H5 is tested
  with enough systems. Current evidence suggests about three factors.
- An ordinal L0–L9 ladder (see §4).

## 4. Fundamental problems found in the founding directive

These are stated directly, as the directive asks (§36).

**F1 — Critical. The §11 capacity rule confounds capacity with sample size.**
"Highest difficulty where the 95% lower confidence bound of success ≥ 0.80"
depends on n. With a one-sided 95% Clopper–Pearson bound, certifying 0.80
needs 14/14, 20/20, 28/30, 45/50 or 87/100 successes. A model whose true
success rate is 0.90 at some difficulty gets certified there with probability
0.12 at n=20, 0.41 at n=30, 0.62 at n=50 and 0.88 at n=100 (computed with
SciPy, 2026-11-28). The same model therefore gets a *higher* frontier when it
is tested longer. **Fix (RD-003):** fit a per-family psychometric model
P(success | d, B) (logistic or IRT-style, hierarchical over structures) and
report the point estimate d₈₀ with a credible or confidence interval. Keep the
LCB rule only as a separately labelled, conservative "certified frontier"
with n fixed in the protocol.

**F2 — High. "Human-independent" cannot mean prior-free.** See §3. The
philosophy text must be reworded before anything is published (RD-001).

**F3 — High. The L0–L9 ladder is an unsupported ordering.** Self-improvement
does not imply discovery, and discovery does not imply transfer. A ladder
invites exactly the single-number reading that §14 forbids. **Fix (RD-002):**
use per-axis evidence certificates, each with its own evidence level. No level
labels until validated.

**F4 — Critical (resourcing). Population-level analyses need many systems.**
Factor analysis (H5), predictive validity (H7) and equating (H10) need
dozens of evaluated systems. A single-researcher setup typically runs a few
open-weight models on one consumer GPU. Small open-weight models can raise
that to perhaps 10–20, which is still thin for factor analysis. Non-LLM agents (search,
heuristics, RL) help the *instrument* validation but not the claims about
LLMs. **Consequence:** H5, H7 and H10 cannot be tested on local resources
alone. This needs cloud API budget, user approval, and published results from
others.

**F5 — Medium. Cross-family difficulty is not commensurable.** The directive
already allows for this (§10). It must be enforced in code: no API returns a
cross-family scalar unless a linking study exists.

## 5. Resulting research direction (proposed, RD-010)

DOGAN v0.x is reframed as:

> A protocol and reference implementation for estimating **resource-conditioned
> capacity frontiers on solver-certified structural difficulty scales**, with a
> mandatory **seed / structure / generator generalisation hierarchy**, for
> declared families of interactive environments. Human performance is optional
> auxiliary data and is never used to scale, normalise or cap.

The first scientific question (M08–M12) is not "how intelligent are models?"
but:

> **Do structural, solver-certified frontiers predict success on held-out
> generators better than (a) raw accuracy, (b) instance size and (c) LLM-rubric
> demand annotations?**

If the answer is no, DOGAN's core claim fails, and that will be reported.

## 6. Second pass (2026-11-28, full-text reads)

- **Main competitor is ADeLe, not ARC.** ADeLe already owns the estimator
  (logistic τ-crossing, non-populational, extendable). DOGAN's claim reduces
  to the *axis*: exact generator-computed demands instead of LLM-annotated,
  human-anchored rubric demands. The decisive experiment (M12) therefore
  runs both annotations **on the same DOGAN items** and compares instance-level
  AUROC, ECE and log-loss under generator-OOD holdout. Its feasibility is
  within-system, so it is partly testable on local models.
- **New null model (from ADeLe's "amalgamation").** Structural parameters
  must beat a per-step reliability model P = (1 − ε)^n. Otherwise the
  frontier measures reliability, not capability.
- **Human-psychometric ancestry made explicit.** Embretson's cognitive design
  system + LLTM is the conceptual source of C1. The paper must frame DOGAN as
  "explanatory item modelling for machines" and cite it.
- **Adopted from ARC-AGI-3 (full text):** the MDL-style distinctness test for
  held-out generators, and the random-policy win-probability bound as a
  negative-control certificate.
- **Strengthened F4:** Burnell et al.'s 3-factor solution on 29 models had
  poor fit (CFI 0.70, RMSEA 0.26). Factor-analytic H5 is out of reach. Use
  non-populational profiles instead (RD-015).

## 7. Third pass (2026-11-29): Hernández-Orallo & Dowe 2010, full text

The anytime universal intelligence test already states DOGAN's core
principle in so many words: item difficulty "determined theoretically and
not experimentally". It also proposes:
- adaptive difficulty;
- a random-agent-at-zero control ("balanced environments");
- a ban on dead task parts ("reward-sensitive");
- a separate speed axis.

It contains **no implementation and no experiments**.

Therefore C1 narrows to the **operationalisation and empirical validation**
of that principle for modern AI systems:
- certified generators with declared structural features;
- calibration of difficulty weights on reference agents;
- executable validity gates (discriminant gate, P_win ≤ 1e-4, no removable
  structure);
- calibrated frontier intervals (SIM-003);
- the predictive test H7.

DOGAN's empirical finding that structural size ≠ experienced difficulty
(EXP-003, EXP-007) answers a question this paper raised (§4.1) but left open.
See research/literature/notes/hernandez2010anytime.md (RD-038).
