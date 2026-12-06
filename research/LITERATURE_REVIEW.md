# DOGAN Literature Review (M01, v0.1)

Status: first pass, 2026-11-28. Second pass the same day: full-text or
targeted full-text reading of ARC-AGI-3, ADeLe, METR, Bean et al., Reasoning
Gym, Burnell et al. and Kapoor et al., plus claim checks in 5 more. Notes are
in `research/literature/notes/`. **Where a note contradicts this file, the
note wins.** Every cited source was resolved against arXiv or
Crossref by `scripts/verify_sources.py` (see `SOURCE_VERIFICATION.md`, 97/97
verified). **Review depth matters**: for most works this pass is based on the
registry abstract plus the reviewer's prior familiarity with the work, not on a
fresh full-text reading. The depth for each work is recorded in
`PRIOR_ART_MATRIX.csv` (`abstract`, `abstract+prior`, `full-text`). No claim in
this file about a paper's internals should be cited in the DOGAN paper until the
row is upgraded to `full-text`. That upgrade is tracked in `NEXT_ACTIONS.md`.

The review is organised by the question DOGAN must answer, not by field.

---

## 1. Can intelligence be defined and measured independently of humans?

### 1.1 Universal intelligence (Legg & Hutter, `legg2007universal`)

- **Aim:** a formal, observer-independent definition of machine intelligence.
- **Definition:** expected performance of a policy over all computable
  reward-summable environments, weighted by 2^(−K(μ)) (Kolmogorov complexity
  of the environment).
- **Method / maths:** algorithmic information theory, Solomonoff prior
  (`solomonoff1964formal`), AIXI (`hutter2005uai`) as the maximiser.
- **Human dependence:** none in the definition. That is exactly the property
  DOGAN wants.
- **Computability:** incomputable (K is incomputable; the sum is over an
  infinite class). It is a definition, not a test.
- **Key weakness for DOGAN:** Leike & Hutter (`leike2015bad`) show that the
  measure depends on the choice of universal Turing machine with no invariance
  theorem, and that with adversarial reference machines "every policy is Pareto
  optimal". Hibbard (`hibbard2009bias`) shows a bias / No-Free-Lunch result
  for finite versions. **Consequence: "human-independent" does not mean
  "assumption-free". Removing the human prior replaces it with a designer
  prior (the reference machine, or in DOGAN's case the generator family).**
  DOGAN must declare that prior, not hide it.
- **What DOGAN takes:** environment-distribution framing, complexity weighting
  as an explicit, declared design choice; never a claim of universality.

### 1.2 Anytime universal tests (Hernández-Orallo & Dowe, `hernandez2010anytime`; C-test `hernandez2000beyond`; Legg & Hutter tests survey `legg2007tests`)

- **Aim:** turn universal intelligence into a practical test that adapts the
  complexity of environments to the agent and can be stopped at any time.
- **Relevance:** this is the closest conceptual ancestor of DOGAN's
  "open-ended, adaptive, human-independent" idea. It already proposes
  environment generation by complexity, adaptive difficulty and anytime
  scoring (2010). DOGAN cannot claim these ideas as new.
- **Known limitations (from the later literature, notably `hernandez2017measure`):**
  practical environment classes were simple, the complexity approximations
  (Levin-style) are machine dependent, and the tests were not validated
  against external performance at scale.
- **What DOGAN must add to be worth doing:** modern agents (LLMs), certified
  solvability, resource conditioning and, above all, *empirical* validity
  evidence that the original programme lacked.

### 1.3 Ability-oriented evaluation (Hernández-Orallo `hernandez2017abilities`, `hernandez2017measure`, `hernandez2020twenty`)

- Argues for moving from task-oriented to ability-oriented measurement and,
  in `hernandez2020twenty`, explicitly "beyond the human judges too".
- Provides the psychometric vocabulary DOGAN needs: ability vs. task demand,
  item difficulty independent of populations, the problem of
  non-populational inference (one AI system is not a sample from a population).

### 1.4 Chollet, On the Measure of Intelligence (`chollet2019measure`)

- **Definition:** skill-acquisition efficiency over a scope of tasks, with
  respect to priors, experience and generalisation difficulty.
- **Formal part:** algorithmic-information-based definition; also incomputable
  in general.
- **Human dependence:** strong by design. "Core Knowledge" human priors are
  assumed, and ARC is calibrated so that humans can solve it.
- **DOGAN contrast:** DOGAN agrees that efficiency relative to priors and
  experience is central (H3, §12 of the directive). It disagrees that human
  priors should bound the task space. **But Chollet's point that intelligence
  is only meaningful relative to a declared scope of tasks applies to DOGAN
  as well.**

### 1.5 Levels of AGI (`morris2023levels`)

- A taxonomy of performance (depth) × generality (breadth) × autonomy.
- Performance levels are defined by **percentiles of skilled adults**. That is
  a direct human-normalised scale, so DOGAN diverges here.
- Lesson: their argument that levels need benchmarks that do not yet exist is
  correct. DOGAN's original L0–L9 ladder has the same problem *and* adds an
  unsupported ordering (see `NOVELTY_ANALYSIS.md` §4, RD-002).

### 1.6 No Free Lunch (`wolpert1997nfl`)

- Averaged over *all* problems, all optimisers are equal. So any non-trivial
  intelligence score must privilege some distribution of problems.
- For DOGAN this is a theorem, not a nuisance: a capacity profile is always
  relative to a declared generator distribution.

## 2. How do modern benchmarks measure capability?

### 2.1 Interactive, novel-rule environments

| Work | What it does | Human dependence | Notes for DOGAN |
|---|---|---|---|
| ARC-AGI-1/2 (`arc2024report`, `arc2025agi2`) | static grid puzzles, few-shot rule induction | calibrated so humans solve tasks | private sets against contamination |
| ARC-AGI-3 (`arc2026agi3`) | interactive turn-based games, no instructions; agents must explore, infer goals, plan | difficulty "calibrated via extensive testing with human test-takers"; efficiency scored against **human action baselines** | the closest current benchmark to DOGAN's U01/U07/MVP-A. DOGAN's difference must be structural (solver-certified) difficulty and no human normalisation |
| WorldTest / AutumnBench (`warrier2025worldtest`) | world-model learning judged through environment-level queries (reachability, counterfactuals), not only reward | compares to humans | strong idea DOGAN should adopt: test the *learned model* with queries, not just task return |
| CausaLab (`causalab2026`) | hidden random SCM; agent intervenes; scores both prediction and mechanism recovery | none essential | very close to DOGAN U06. Key finding: high task accuracy with poor mechanism recovery (92% accuracy vs 0.471 edge F1 for one frontier model, per abstract) |
| BALROG (`paglieri2024balrog`), NetHack/Crafter-class environments | game-based agent evaluation | mixed | long-horizon agentic evaluation exists |
| General Game Playing (`genesereth2005ggp`), Ludii (`piette2019ludii`), GVGAI (`perez2018gvgai`) | rules given in a description language; agent must play unseen games | none essential | prior art for U04 "procedurally generated games". GGP gives rules; DOGAN's U04 variant hides them |

### 2.2 Procedural / dynamic generation with verifiers

| Work | Contribution | Gap relative to DOGAN |
|---|---|---|
| Procgen (`cobbe2019procgen`) | procedural RL levels; train/test level splits | splits are over seeds within one game ("same family") |
| Kirk et al. ZSG survey (`kirk2021zsg`) | taxonomy of generalisation splits in RL (IID, OOD, combinatorial) | directly supports DOGAN's split hierarchy; DOGAN should adopt its vocabulary |
| Reasoning Gym (`stojanovski2025rg`) | 100+ generators with verifiers and adjustable complexity | built for RLVR training, single-turn; no capacity-frontier estimation, no held-out-generator protocol |
| DyVal (`zhu2023dyval`) | DAG-based generation with controllable complexity | complexity = graph size/depth; single-turn reasoning |
| NPHardEval (`fan2023nphard`) | tasks organised by complexity class, refreshed monthly | complexity class ≠ instance difficulty; no resource conditioning |
| Faith and Fate (`dziri2023faith`), Illusion of Thinking (`shojaee2025illusion`) | controlled compositional/puzzle complexity sweeps reveal collapse beyond a size | strong evidence that **structural size predicts failure**, which supports a frontier view. Also a warning: the second paper's conclusions were contested over budget/output-length confounds, which is exactly the confound DOGAN's resource conditioning must control |
| CLRS (`velickovic2022clrs`) | algorithmic reasoning with size generalisation | neural-architecture focus |
| EsoLang-Bench (`esolang2026`), PyLang (`pylang2026`) | program synthesis in unfamiliar languages | prior art for MVP-C. Their languages are fixed and public, so contamination grows over time; DOGAN's generated ISAs avoid that |

### 2.3 Capability profiles and prediction

- **ADeLe / General Scales (`zhou2025adele`).** 18 rubric-based demand scales,
  automatically annotated per instance, yield ability profiles for 15 LLMs that
  predict instance-level success in- and out-of-distribution. **This is the
  strongest prior art for DOGAN's "capacity profile + predictive validity"
  goal (H7).** The difference is that ADeLe's demand levels are annotated by an
  LLM using rubrics. DOGAN's would be structural parameters computed from the
  generator. Whether structural demands predict better than rubric demands is
  an open, testable question. It is a candidate DOGAN contribution.
- **Measurement layouts (`burden2023triangulation`).** Bayesian models in which
  instance features interact with latent capabilities. This is the right
  statistical machinery for DOGAN's capability estimator.
- **Factor structure (`burnell2023structure`, `ruan2024observational`).** LLM
  benchmark results are low-rank, with about three factors in Burnell et al.
  This is direct evidence against assuming 15 separable dimensions (D01–D15).
- **METR time horizon (`kwa2025metr`).** Logistic fit of success against log
  human completion time. The 50% crossing is reported as the "horizon".
  Structurally this is the same object as DOGAN's proposed capacity frontier,
  but the difficulty axis is **human time**. METR's 2026 note (`metr2026sensitivity`) reports sensitivity of up to 35–100% to modelling choices as
  the suite saturates. Lesson: report model-choice sensitivity from day one.

### 2.4 Psychometrics, IRT, adaptive testing, equating

- IRT for AI (`martinez2019irt`), tinyBenchmarks (`polo2024tiny`) and the
  adaptive-testing position paper (`zhuang2023cat`) show that instance-level
  latent-trait models estimate ability with far fewer items.
- Equating (`kolen2014equating`) is the established theory for H10
  (comparability across DOGAN versions). Anchor-item designs are needed.
  Generated items make "common items" possible via fixed anchor seeds.
- Construct validity (`cronbach1955construct`, `messick1995validity`,
  `raji2021everything`, `bean2025constructs`). Bean et al. reviewed 445 LLM
  benchmarks and released a checklist. **DOGAN should adopt that checklist as
  an acceptance gate (M03).**

### 2.5 Statistics of evaluation

- Error bars and clustering (`miller2024errorbars`). Questions drawn from the
  same source are not independent, so clustered standard errors are needed.
  This matches DOGAN's "instances from the same structure are dependent".
- CLT failure at small n (`bowyer2025clt`). Use exact or Bayesian intervals.
- Anytime-valid inference (`howard2021cs`, `waudby2020betting`). Confidence
  sequences remain valid under optional stopping, which is required for
  adaptive frontier search.
- Reporting (`burnell2023rethink`). Report instance-level results, not only
  aggregates.

### 2.6 Contamination, saturation, Goodhart

- Contamination evidence and detection (`sainz2023trouble`, `oren2023proving`,
  `golchin2023timetravel`, `zhang2024gsm1k`). Fresh-instance benchmarks
  (`white2024livebench`, `jain2024livecodebench`) and dynamic ones
  (`kiela2021dynabench`).
- Saturation dynamics (`ott2022saturation`), and very hard static sets
  (`phan2025hle`, `glazer2024frontiermath`) that delay saturation without
  removing it.
- Goodhart variants (`manheim2018goodhart`), reward hacking
  (`skalse2022rewardhacking`, `amodei2016concrete`). Generated tasks remove
  *instance* contamination but invite *generator* overfitting. DOGAN's
  held-out-generator split is the counter-measure and must be tested
  adversarially (M10).

### 2.7 Agent evaluation and resources

- `kapoor2024agents`: accuracy-only agent leaderboards mislead, so report
  cost-accuracy Pareto fronts. This supports DOGAN's resource-conditioned
  frontier, and it is prior art for the Pareto framing.
- AgentBench (`liu2023agentbench`), SWE-bench (`jimenez2023swebench`), HELM
  (`liang2022helm`), BIG-bench (`srivastava2022bigbench`), Chatbot Arena
  (`chiang2024arena`): the mainstream evaluation landscape that DOGAN must be
  compared against in M12.
- Tooling: Inspect AI (UK AISI) and OpenAI Evals are harness frameworks. DOGAN
  should provide an adapter to at least one of them, not compete with them.

### 2.8 Learning, transfer, open-endedness

- Meta-learning (`finn2017maml`), continual learning (`kirkpatrick2017ewc`),
  compositional generalisation (`lake2017scan`), in-context learning
  (`brown2020gpt3`), rethinking generalisation (`zhang2016rethinking`), OOD
  survey (`shen2021ood`), human-like learning (`lake2016building`).
- Open-endedness (`hughes2024openended`, `wang2019poet`, `team2021xland`).
  Hughes et al. define open-endedness through novelty *and learnability with
  respect to an observer*. This is directly usable for DOGAN's "Open-endedness"
  law, and it shows that even open-endedness is observer-relative.

### 2.9 Scientific discovery and formal verification

- FunSearch (`romera2024funsearch`), AlphaEvolve (`novikov2025alphaevolve`),
  AlphaGeometry (`trinh2024alphageometry`), AlphaZero (`silver2018alphazero`),
  AI Scientist (`lu2024aiscientist`).
- Lean 4 (`moura2021lean4`), miniF2F (`zheng2021minif2f`), PutnamBench
  (`tsoukalas2024putnambench`).
- Lesson: verifiable discovery works when there is a machine-checkable
  evaluator (a score function, a proof checker). The AI Scientist line shows
  the opposite failure: judging by prose quality. DOGAN's Frontier programme
  should start from evaluator-backed problems (combinatorial bounds,
  program-size records), not from open conjectures.

### 2.10 Causality and experiment design

- Pearl (`pearl2009causality`). Text-level causal benchmarks (CLadder
  `jin2023cladder`, Corr2Cause `jin2023corr2cause`) test *reasoning about*
  causality. Interactive ones (CausaLab) test *discovery*. DOGAN U06 belongs to
  the second class.
- Bayesian experimental design (`rainforth2023boed`) gives a principled
  "intervention efficiency" reference: expected information gain of the
  optimal next experiment. This could become an oracle-free efficiency
  baseline.

### 2.11 Metacognition and calibration

- `guo2017calibration`, `kadavath2022know`. Calibration error is a
  well-defined, cheap metric for D11 if the protocol elicits probabilities
  before verification.

---

## 3. Synthesis: what the literature says about DOGAN's starting claims

1. **"Measure intelligence without human reference."** Feasible for
   difficulty *scaling* (use structural parameters and solvers), and this is
   genuinely uncommon in current LLM benchmarks (ARC-AGI-3 and METR both use
   human calibration). It is **not** feasible to escape a *prior*: NFL, Leike &
   Hutter and Hibbard show that every score is relative to a declared task
   distribution. The project philosophy must be restated accordingly
   (RD-001, RD-006).
2. **"Open-ended, non-saturating."** Prior art: anytime tests (2010) and
   general scales (2025). Achievable in DOGAN only along axes where generators
   can scale difficulty *and* solvers can still certify instances. Beyond the
   certifiable range, DOGAN can only report lower bounds.
3. **"15 separable dimensions."** Contradicted by current factor-analytic
   evidence (about three factors for LLM benchmarks). Treat D01–D15 as a
   hypothesis space and test separability (H5) before reporting per-dimension
   scores.
4. **"Capacity = highest difficulty with LCB ≥ 80%."** Structurally the same
   as METR's horizon and IRT ability thresholds. It is a sound idea, but the
   LCB-threshold rule as stated confounds capacity with sample size (see
   `protocols/PROTOCOL_v0.1.md` §3).
5. **"Learning vs. memorisation by A/B design."** Standard ablation logic.
   The novelty lies only in enforcing matched budgets and placebo experience
   inside an evaluation standard.
6. **L0–L9 levels.** There is no literature support for a single ordinal
   ladder across these capabilities. Levels of AGI itself uses two axes, and
   the factor evidence suggests several dimensions. Replace with multi-axis
   evidence certificates (RD-002).

## 4. Not yet reviewed (tracked in NEXT_ACTIONS.md)

- Full-text reading of the 14 "core" works (marked `core=yes` in the matrix).
- Inspect AI and OpenAI Evals internals (adapter design, M07).
- ~~Item-difficulty modelling from generator features~~. Done 2026-11-28 at
  abstract/secondary level: Embretson CDS (`embretson1998cds`,
  `embretson1999generating`), LLTM (`fischer1973lltm`, `fischer1995lltm`),
  explanatory IRT (`deboeck2004explanatory`), AIG (`gierl2012aig`). See
  NOVELTY §6 and RD-013.
- Benchmarks of interactive program synthesis on *generated* ISAs. No match
  was found in this pass, but absence of evidence is not novelty.
