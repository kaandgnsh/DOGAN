# Roadmap with dependencies (v0.1)

Each milestone lists its hard dependencies and the exit gate it must pass.
"Gate" means a check that can fail. Producing files does not pass a gate.

| ID | Milestone | Depends on | Exit gate |
|---|---|---|---|
| M00 | Project setup | — | repository, charter, decision log, state files exist; licence chosen ✅ |
| M01 | Literature | M00 | sources machine-verified; prior-art matrix; novelty analysis with honest verdict ✅ (abstract-level; full-text pass open) |
| M02 | Theory | M01 | operational definition and estimands written; H1–H10 restated falsifiably; independent-reviewer critique with no open Critical item |
| M03 | Measurement protocol | M02 | protocol v0.1 frozen; Bean et al. construct-validity checklist passed; explanatory-IRT review done |
| M04 | Universe engine | M03 | deterministic generators, certificates, split machinery, commit-reveal; property tests green |
| M05 | MVP families | M04 | the 6 acceptance criteria in MVP_SCOPE for `hrd`, `isa`, then `xfer` |
| M06 | Reference systems | M05 | discriminant-validity gate passed in every family |
| M07 | Local model integration | M04 | Ollama adapter, model detection, offline sandbox, budget enforcement, usage logging |
| M08 | Statistical validation (pilot) | M06, M07 | monotonicity check; variance components; power-based n for M11 |
| M09 | Adaptive frontier engine | M08 | frontier recovery on simulated agents with known t* (coverage ≥ 93% of nominal 95%) |
| M10 | Security | M07 | sandbox escape tests, verifier tamper tests, generator-overfitting attack test |
| M11 | Real-model experiments | M09, M10 | pre-registered run on local models; all results logged, including failures |
| M12 | External validity | M11 + ≥ 20 systems | H1/H5/H7 tests. **Blocked on resources (F4)** |
| M13 | Standard and passport | M11 | normative protocol v0.2, JSON passport schema, equating plan |
| M14 | Extended universes | M13 | each new family passes the M05 gates |
| M15 | Frontier discovery | M13 | evaluator-backed open problems only; novelty check workflow |
| M16 | Paper | M11 (M12 for the strong version) | every empirical claim linked to an EXPERIMENT_REGISTRY entry |
| M17 | Replication package | M16 | a third party, or a clean container, reproduces the headline numbers within their CIs |
| M18 | Publication prep | M17 + user approval | Zenodo/arXiv/HF materials; **no submission without approval** |
| M19 | Scientific review | M18 | feedback requests sent (approved), responses logged |
| M20 | Institutional outreach | M19 + quality gate §31 | personalised drafts; **sent only with approval** |
| M21 | Continuous development | — | versioned releases, anchor-based equating |

Critical path: M02 → M03 → M04 → M05 → M06 → M08 → M09 → M11 → M16.
M07 and M10 run in parallel with M05/M06.
