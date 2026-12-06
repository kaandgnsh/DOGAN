# Research Gaps (M01, v0.1)

Gaps found in the abstract-level pass. Each gap names the evidence for it,
how DOGAN would address it, and the observation that would close it as "not a
gap after all" (because the full-text review finds prior work).

| ID | Gap | Evidence (this pass) | DOGAN response | Closed as "not a gap" if |
|---|---|---|---|---|
| G1 | LLM/agent capacity frontiers on **non-human** difficulty axes with **solver certificates** | ARC-AGI-3 and METR use human calibration; Reasoning Gym, DyVal and NPHardEval have knobs but no frontier estimation or certificates | C1: certified structural scale + psychometric frontier fit | a full-text review finds frontier estimation on certified generator parameters |
| G2 | Generalisation reported as a **hierarchy** (seed / structure / generator), not one OOD number | Kirk et al. taxonomy exists for RL; LLM benchmarks report single splits | C2: mandatory split-level frontiers | an existing LLM benchmark already reports the three levels |
| G3 | Difficulty × budget frontier (d\*(B)) for LLM agents | Kapoor et al.: cost-accuracy at fixed tasks only | C3 | prior work fits frontiers as a function of budget |
| G4 | **Head-to-head** test of structural vs rubric-annotated demands as predictors of new-task success | ADeLe uses rubric demands; no structural-feature comparison found | M12 main experiment | ADeLe or a follow-up already compares against generator features |
| G5 | Validity studies for *generated* interactive benchmarks (positive/negative controls, monotonicity, discriminant validity between controls) | most generator papers report model scores, not instrument validity | M05/M08 acceptance gates | — (methodological; still worth doing even if not novel) |
| G6 | Learning gain at **matched budget with placebo experience** inside an evaluation standard | ablations are common in papers; not standardised in eval protocols | §12 paired design | an existing protocol standardises it |

Known **non-gaps** (do not spend effort claiming novelty here):
human-independent definitions; adaptive anytime tests; hidden-SCM causal
discovery; unfamiliar-language program synthesis; cost Pareto reporting;
contamination-resistant fresh instances.
