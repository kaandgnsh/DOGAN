# M02 Reviewer-Mode Critique of THEORY.md and Protocol Draft 0.1

Date: 2026-11-28. Reviewer: AI self-critique (directive §34). **This is not
independent review.**

| ID | Area | Finding | Severity | Resolution |
|---|---|---|---|---|
| RV-1 | Mathematical soundness | **β identifiability.** If β is calibrated only on strong reference agents (eliminator, exact search), they succeed at almost every d and β is not identifiable. Calibration needs references whose success *varies* over Θ_G | High | Calibrate β on **budget-truncated** reference agents (search and eliminator at several reduced budgets) so the reference success spans (0, 1). Added to protocol §2 |
| RV-2 | Statistical validity | **Few clusters.** The structure-level bootstrap undercovers when there are few structures per difficulty level (SIM-001 B quick run: 0.83–0.87 at 4–5 structures). See full results | High | **Partly resolved (2026-11-29).** SIM-001: structure bootstrap max 0.90. SIM-002: one fresh structure per item (RD-018) gives 0.91–0.935, still 2–3 points under nominal. Downgraded to **Medium**, carried into M09 as SIM-003. **Closed 2026-11-29 (SIM-003): the profile-likelihood interval reaches 0.947–0.960 coverage; default per RD-031** |
| RV-3 | Mathematical soundness | **Marginal vs conditional frontier.** With structure random effects, t\* of the population-averaged curve ≠ t\* at u = 0. The two answer different questions | Medium | Report the **marginal** t\* (the frontier for a fresh item from the family) as primary. Conditional t\* is reported only with σ². Declared in protocol §2 |
| RV-4 | Experimental design | **Run-level stochasticity.** LLM sampling makes the same item succeed or fail across runs. Treating single runs as items conflates item and run variance | Medium | Run r ≥ 2 attempts per item on a subsample to estimate run variance; the bootstrap order is family → structure → item → run (after METR) |
| RV-5 | Construct validity | **Path dependence.** With multi-feature β, t\* depends on the chosen 1-D path through Θ_G | Medium | Each family declares one primary path a priori (MVP_SCOPE); secondary paths are reported as such (OQ-5) |
| RV-6 | Benchmark integrity | **General knowledge vs generator leakage.** THEORY Q3 accepts generic knowledge as capability. A model trained on many public lookalike generators (the ARC-AGI-3 §1.3.3 warning) gains "generic" skill that is really family-specific | High | Private generator variants and held-out generator families distinct by the MDL test; public-vs-private frontier gap monitored as a leakage signal (R4) |
| RV-7 | Generalisation | **The MDL distinctness proxy is gameable by the designer** (solver source length depends on coding style) | Low | Record it as a heuristic; also report behavioural distinctness: reference-agent transfer between G and G′ |
| RV-8 | Practical usefulness | Whether 9B local models leave the floor at all (R5) is unknown | Medium | M05 families must include tutorial-level d where the heuristic succeeds; check floor effects in the first M11 pilot |

## Gate decision (updated 2026-11-29)

**M02 closes.** No Critical or High item remains open in design:
- RV-1 and RV-6 are resolved in design.
- RV-2 is downgraded to Medium with a concrete follow-up (SIM-003).
- The amalgamation-null identifiability concern is resolved by RD-019.

Residual risk: interval coverage is about 0.92, not 0.95. Until SIM-003, all
reported frontier intervals carry the label "nominal 95%, simulated coverage
≈ 0.92".

## Original gate notes (2026-11-28)

- RV-2 is pending SIM-001.
- RV-1 and RV-6 are resolved in design (protocol updated); no implementation
  exists yet.
- M02 can close once SIM-001 B is resolved and the protocol text reflects
  RV-1 to RV-5.
