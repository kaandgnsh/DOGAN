# Reading notes — METR time horizon (`kwa2025metr`, arXiv 2503.14499)

Review depth: **full-text, targeted sections**: §2–§5 main text, read
2026-11-28. Not read: appendices (including C.4, the IRT comparison).

## Facts relevant to DOGAN

- Suite: HCAST (97 tasks), RE-Bench (7 tasks) and SWAA (66 tasks), 169 tasks
  in total. 148 tasks have human baselines (> 800 baselines, 2,529 hours,
  skilled professionals). 21 tasks use researcher estimates (§2.1–2.2).
- **Model (§3.1):** p_success = σ((log h_agent − log t_task) · β_agent).
  The agent's horizon is h_agent at 50%. t_task is the geometric mean of
  successful human times. Footnote: "like IRT … but unlike IRT, we use
  difficulty ratings directly based on human baseline time rather than
  ratings learned from agent performance."
- Continuous scores are binarised at a human-defined threshold. Runs: 8 per
  agent–task pair. Tasks are weighted by 1/√(family size).
- **Uncertainty (§3.2):** a three-level hierarchical bootstrap (task family →
  task → run) with 10,000 samples. **Errors are highly correlated across
  models** because tasks of equal human time vary widely in difficulty for
  models. The slope across models is therefore known better than any single
  model's horizon.
- 80% horizons are 4–6× shorter than 50% horizons. 95% horizons cannot be
  estimated with this dataset (§3.2.1).
- External validity (§4): SWE-bench Verified replication, 16 "messiness"
  factors (worse performance on messier tasks at equal length) and internal
  PRs. Agents match *contractor* time, not *maintainer* time. **The human
  difficulty scale depends on which humans are timed (5–18× spread).** This is
  direct evidence for DOGAN's motivation that human-referenced scales are
  population-dependent.
- Failure taxonomy (Table 2): premature abandonment, repeated failed
  actions, poor planning, reasoning errors.

## Consequences for DOGAN

1. The frontier model form is confirmed as prior art (METR, ADeLe, IRT).
   DOGAN's difference is the axis. Here the axis is human time, and its value
   depends on the population of timed humans.
2. **Advantage of generated items to test (new, H4-adjacent).** METR's
   per-model uncertainty is dominated by *item sampling* at a fixed
   difficulty. With generators, DOGAN can draw fresh items at any d, so item
   variance can be estimated directly (structure-level random effect) and
   reduced by sampling more. This should give tighter per-system frontier
   intervals at equal compute. It is testable in M09 by simulation and in M11
   on real models.
3. Adopt the hierarchical bootstrap order (generator family → structure →
   seed → run), inverse-√ family weighting as a sensitivity variant, and a
   failure taxonomy logged per run (abandonment, repeated actions, invalid
   actions, reasoning error).
4. Report τ = 0.5 alongside τ = 0.8. METR's 4–6× gap shows that the τ choice
   changes conclusions, so the sensitivity set in RD-009 stays.
