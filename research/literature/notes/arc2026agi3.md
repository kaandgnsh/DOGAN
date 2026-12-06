# Reading notes — ARC-AGI-3 (`arc2026agi3`, arXiv 2603.24621v2, 2026-04-17)

Review depth: **full-text** (main text, §1–§8, read 2026-11-28; references
skimmed).

## Facts relevant to DOGAN (section numbers are the paper's)

- **Environments are hand-designed** by an in-house "game studio" (§3.1–3.2),
  not procedurally generated. 25 public, 55 semi-private and 55 fully private
  environments (Table 1). Each has ≥ 6 levels; observations are a 64×64 grid
  with 16 colours; the action space is ≤ 5 keys + undo + one cell-click
  (§2.3).
- **Definition of intelligence: action efficiency** on first contact (§2.2).
  Internal reasoning and tool calls are *not* counted as actions. Compute is
  reported only on a separate cost axis of the leaderboard (§4.3).
- **Scoring (RHAE, §4.1).** Per-level score is min(1.15, (h/a)²), where h is
  the "upper-median best" human action count among 10 testers per
  environment. Levels are weighted linearly, there is a per-environment cap,
  and the benchmark score is the mean over environments. **Machine
  performance is explicitly normalised to, and capped at 1.15× of, human
  efficiency.** This is the strongest contrast with DOGAN's
  "no human cap" law.
- **Human calibration (§5).** An environment is included only if ≥ 2 of 10
  untrained people fully solve it. In total: 486 participants, 414 candidate
  environments, 2,893 attempts.
- **Difficulty** comes from composition across levels. "Single mechanic
  scaled in size" is treated as an anti-pattern (§3.4). This directly
  challenges DOGAN's plan of scaling structural parameters within one
  generator. DOGAN must show that its parameter scaling is not just "size".
- **Novelty test between environments (§3.4).** Two environments count as
  insufficiently distinct if a single program solving both is ≥ 50% shorter
  than the two separate solution programs concatenated. This is an MDL-style
  distinctness criterion. **Adopt it as a held-out-generator distinctness
  check.**
- **Negative control (§3.5).**
  - Random play for 50k and 1M steps must not beat non-tutorial levels.
  - A reachable-state graph gives a bound on the random win probability.
    Acceptance requires P_win(random) ≤ 1e-4 per level.
  - **Adopt** as a formal negative-control certificate in DOGAN generators.
- **Contamination warning (§1.3.3).** The authors believe ARC-AGI-1 and 2 were
  attacked by *dense sampling of the task space with generated lookalike tasks
  plus verifiers*. Evidence offered: a model used the ARC colour mapping
  without being told it. **This is the main threat to any generator-based
  benchmark, DOGAN included (R4).** It argues for private generator variants
  and held-out generator families that are distinct by the MDL test above.
- **Harness vs model (§4.3.1).** The official leaderboard uses no harness,
  one fixed system prompt and no tools. A hand-built harness took one model
  from 0.0% to 97.1% on one environment and left it at 0.0% on another. This
  is evidence for DOGAN's strict Core/Agent separation and for H6.
- **Budget:** the agent is cut off after 5× the human median actions per
  level (§4.3). This is a human-derived budget.
- **Results at launch** (Table 2, semi-private): frontier models score
  0.1–0.5%. Preview-competition winners used informed search / RL (§6.1).
- **Statistics: the paper reports no confidence intervals or test-retest
  reliability for AI scores.** Ten human testers per environment define the
  baseline, and the sampling error of the "upper-median best" baseline is not
  discussed. (Observation from this reading; to be double-checked against
  the ARC website.)

## Consequences for DOGAN

1. The contrast claim is confirmed at full-text level: ARC-AGI-3 uses human
   calibration for inclusion, human-normalised scoring, a human-derived cap
   and a human-derived budget. DOGAN uses none of these.
2. Two concrete methods to adopt: the MDL distinctness test and the random-win
   probability bound (`MVP_SCOPE` acceptance criteria 7–8, added
   2026-11-28).
3. One concrete threat to answer: generated-lookalike overfitting. The
   generator split must be distinct by a measurable criterion, not by the
   designer's judgement.
4. One design tension to resolve (OQ-9): ARC argues that difficulty should
   come from composition, not size. DOGAN's difficulty parameters must
   include compositional depth (rule interaction depth, number of mechanics),
   and H2/M08 must test whether size-only parameters carry signal.
