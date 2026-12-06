# Zero-Cost Experiment Plan (draft 2026-11-29, pre-registered before any free-tier data)

All runs go through `dogan run --model free:<provider>/<model> ... --out <file>`.
Re-running the same command resumes from the checkpoint. A run stops with
exit code 4 when the day's free quota ends.

## Quota arithmetic (the binding constraint)

A hosted chat episode re-sends the conversation on every turn, so the token
cost grows with the number of turns. These are estimates only, and the first
calibration day measures them:

| family | turns per episode | prompt tokens / episode | output tokens / episode (reasoning model) | total |
|---|---|---|---|---|
| hrd, B = 8 | about 10 | about 5k | 2–10k | **7–15k** |
| xfer v2, B = 6 | about 8 | about 4k | 2–8k | 6–12k |
| isa v4, B = 12 | about 16 | about 9k | 3–15k | 12–24k |

Groq's reported 200k tokens/day for `gpt-oss-120b` therefore gives roughly
**10–25 episodes per day**. The guard's own cap is 180k, a safety margin.
NVIDIA has no published daily cap (≈ 40 RPM), so it is likely the larger
source. OpenRouter's 50 RPD gives only about 4 episodes per day.

## Removing unnecessary calls (without changing what is measured)

1. **Checkpoints.** Completed episodes are never re-run (`--out` resume).
2. **Canary items.** Each run day starts with the same 3 items to detect
   silent provider-side model drift, instead of re-running whole cells.
3. **Adaptive cell choice.** After the calibration day, test only the 2–3
   difficulty levels around the system's estimated frontier. Cells far below
   (certain success) or far above (certain failure) carry almost no
   information for the frontier fit.
4. **Early stop on `done`.** Already in the protocol: a model that ends
   experimenting early saves turns.
5. **Not done, on purpose:** batching several experiments into one turn.
   This would cut calls by about 3×, but it changes the construct, because
   adaptive experimentation becomes a fixed design. It may only appear as a
   separately named harness variant, never mixed with the main protocol.

## Queue (in order; each item is a pilot unless its n is reached)

| # | Experiment | Hypothesis | System(s) | n | Approx. days of Groq quota |
|---|---|---|---|---|---|
| Q0 | **Floor diagnosis, local, no quota:** find the easiest cells where local models leave the floor (hrd A=2/V=2/R=1 with larger budgets; xfer S=2) | design check (R5) | local Ollama models | 20 per cell | 0 (local GPU) |
| Q1 | Calibration day: 3 canary items per family, to measure real tokens per episode | — | gpt-oss-120b (Groq) | 9 | 1 |
| Q2 | Pilot frontier on hrd R = 1..5, B = 8 | profile, H4 | gpt-oss-120b | 10 per level | 3–5 |
| Q3 | **H6:** reasoning effort low vs high on the same hrd items (provider parameter, recorded in the spec) | H6 | gpt-oss-120b | 30 + 30 | 4–6 |
| Q4 | **H3:** xfer matched vs placebo vs scratch (EXP-012 design) | H3 | gpt-oss-120b | 20 × 3 | 4–6 |
| Q5 | **H2:** hrd seed vs skin vs structure with in-context experience (H2_DESIGN.md) | H2 | gpt-oss-120b | 30 × 3 | 6–9 |
| Q6 | **H7 pilot:** frontiers of every confirmed free model (about 5–8) on hrd + xfer, against held-out success on hrd-set (generator holdout) | H7 | all confirmed free models | per model about 40 | spread over all providers |

The OpenRouter continuation of Q2 is specified in
[`EXP-016`](../experiments/EXP-016.md). Its daily canaries share the provider
quota with the pilot episodes.

## Reporting rules for this plan

- Every result states its n, CI and whether it is pilot or confirmatory.
  With these quotas, **all H7 results are pilot**: fewer than 20 systems
  (P3.2).
- The provider, model alias, run dates, canary results and the `trains_on_inputs`
  flag go with every table.
- Only public development items are used on free providers. Private test
  items stay unused until a provider with `trains_on_inputs=false` and a
  pinned version is available.
