# Zero-Cost Policy

**Decision (founder, 2026-11-29): the personal spending budget of DOGAN is 0 USD / 0 TL.
This decision is final.** It replaces any earlier budget plan. Recorded as RD-035.

## Rules

1. **No paid API calls, credit purchases, paid servers, or paid publication.**
   Every model call goes through a local model or a free endpoint behind
   ZeroCostGuard (`dogan.adapters.zero_cost`).
2. **Only confirmed free endpoints.**
   - A model may be called only if it is listed in `src/dogan/adapters/FREE_MODEL_REGISTRY.json`
     **and** the operator has confirmed, in the provider console, that it is
     free (`dogan free confirm <provider> <model>`).
   - Third-party reports of free quotas are not enough on their own.
3. **The quota ends the run.**
   - The guard counts requests and tokens per model per day, using caps set at
     or below the reported free quota.
   - At a cap, or on HTTP 402/429, the run stops. It never waits for a
     billing upgrade, never switches to another model or provider, and never
     tops up credits.
   - Runs resume from their checkpoint on a later day.
4. **Nothing is hidden.** The model that answered is always the model in the
   result's `model` field (`free:<provider>/<model>`). No silent fallback
   exists anywhere in DOGAN (server-side fallbacks are also disabled for
   Anthropic, AD-008).
5. **Keys are protected.**
   - Keys are read from the environment or from `~/.config/dogan/keys.env`
     (refused unless mode 0600).
   - Keys are never logged, written to results, or committed.
6. **Benchmark integrity beats quota.**
   - Providers that may train on inputs (`trains_on_inputs` not `false`, for
     example the Gemini and Mistral free tiers) never receive private-split
     items.
   - Only public development items go to them (the guard refuses otherwise).
7. **No quota evasion.** No fake or multiple accounts, no key rotation to
   bypass limits, nothing that violates a provider's terms. One account per
   provider, as the founder's own.
8. **No data leaves the machine without the founder's approval.**
   - The first remote run of each provider is approved explicitly.
   - Each CLI run also states what will be sent and requires `--yes`.
9. **Science is not traded for quota.**
   - If the free quota cannot give enough statistical power, the result is
     reported as a *pilot*, not as a confirmatory test.
   - Designs are not weakened to fit.
   - Budget limits are never "closed" by inventing results.

## What this means for the hypotheses

- **H7** (external validity, primary) needs many distinct systems. Free tiers
  offer perhaps 6–10 distinct models. That is enough for a pilot correlation,
  not for a confirmatory test. Reported accordingly.
- **H2, H3, H6** are within-system and are testable on free tiers over
  several days of quota (see `ZERO_COST_EXPERIMENT_PLAN.md`).
