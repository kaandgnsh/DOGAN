# Construct Validity Checklist (M03 gate)

Source: Bean et al. 2025 (`bean2025constructs`), Appendix A, "Construct
Validity Checklist", reproduced item by item (full-text read 2026-11-28).
The DOGAN column records the current plan. A milestone gate passes only when
every applicable row is `met` or carries a justified `limitation`.

Status values: `planned` (designed, not implemented), `met` (evidence
exists), `limitation` (consciously not done; reason given), `n/a`.

| # | Checklist item (Bean et al.) | DOGAN plan / evidence | Status |
|---|---|---|---|
| 1 | Precise, operational definition of the phenomenon | Per family: the τ-crossing of P(success \| d, B) on declared generator parameters (protocol §2). No claim about "intelligence" in general (RD-001, RD-005) | planned |
| 2 | Scope specified; excluded aspects acknowledged | MVP_SCOPE "out of scope" list; KNOWN_LIMITATIONS | planned |
| 3 | Sub-components measured separately | separate frontiers per family, split level and budget; no pooling across categories (protocol §1) | planned |
| 4 | Control for unrelated tasks affecting results | format/interface practice episodes; placebo family in H3; `INVALID_ACTION` logged separately (OQ-3) | planned |
| 5 | Assess impact of format constraints | run each family in ≥ 2 observation encodings (text grid vs JSON) as a robustness check | planned |
| 6 | Validate automated output parsing | the parser is a deterministic grammar; parser failures are a separate outcome class; unit and property tests | planned |
| 7 | Sampling representative of task space | items are drawn from declared generator distributions; the "task space" is defined *as* the generator family, so representativeness holds by construction *for that family only* | planned |
| 8 | Verify quality of (auto-generated) items | certificates, determinism tests, random-win bound, verifier adversarial set (MVP acceptance 1–8) | planned |
| 9 | Include items testing known LLM sensitivities | skin split (symbol renaming, permutation of object order) is mandatory | planned |
| 10 | Document reuse of prior datasets | none reused; generators are original. If design ideas are adapted (WorldTest queries, ARC MDL distinctness test), this is cited | met |
| 11 | Strengths/limits of adapted prior work | `research/literature/notes/*` | planned |
| 12 | Compare performance against original benchmark | n/a (no dataset adapted) | n/a |
| 13 | Explain modifications to reused datasets | n/a | n/a |
| 14 | Contamination detection tests | fresh items per run; canary strings in public practice items; private generator variants; held-out generator split. Closed-weight contamination of *generators* is not provable (KNOWN_LIMITATIONS 3) | planned |
| 15 | Held-out set for ongoing uncontaminated evaluation | private seeds + held-out generators; commit-reveal (AD-005) | planned |
| 16 | Investigate pre-exposure of source material | generated ISAs/rules have no corpus presence by design; after the public release, monitor public-vs-private frontier gaps | planned |
| 17 | Report sample size and justify power | n from M08 pilot variance (protocol §5); EXP-000 shows why this matters | planned |
| 18 | Uncertainty for all primary scores | hierarchical model intervals + hierarchical bootstrap (family → structure → seed → run) | planned |
| 19 | Human raters: demographics, bias | no human raters in scoring; if optional human data is collected, document it | n/a |
| 20 | Metrics capture variability of subjective labels | no subjective labels; all outcomes are machine-verified | n/a |
| 21 | Qualitative and quantitative failure analysis | per-run failure taxonomy (abandonment, repeated actions, invalid action, wrong hypothesis, budget exhaustion), after METR | planned |
| 22 | Failure modes vs confounders | test the amalgamation null (per-step reliability) and the format-error share against structural parameters (protocol §2.3) | planned |
| 23 | Discuss scoring biases revealed | in M11 report | planned |
| 24 | Experiments to improve model scores | Agent/Adaptive category experiments and harness ablations (H6) | planned |
| 25 | Relevance to real-world applications | H7 external-validity study (M12). Without it, DOGAN's real-world relevance is **unestablished** and must be stated so | limitation (until M12) |
| 26 | Rationale for tasks and metrics tied to the definition | MVP_SCOPE + protocol | planned |
| 27 | Compare with existing evaluations of similar phenomena | ARC-AGI-3, WorldTest, CausaLab, EsoLang-Bench, ADeLe, METR; head-to-head predictive comparison with ADeLe (M12) | planned |
| 28 | Discuss limitations and trade-offs | KNOWN_LIMITATIONS, paper §22 | planned |
