# Free Provider Analysis (2026-11-29)

**Source quality warning.** Official limit pages were not reachable from this
environment. Every quota below comes from third-party reports found by web
search on 2026-11-29. That is why every registry entry has status
`candidate`: the operator confirms it in the provider console before use
(ZERO_COST_POLICY rule 2).

## Summary

| Provider | Free model(s) of interest | Reported free quota | Card | Trains on inputs? | Version pinnable | Verdict |
|---|---|---|---|---|---|---|
| **Groq** | `openai/gpt-oss-120b` | 30 RPM, 1,000 RPD, 8k TPM, **200k tokens/day** | no | **no** (services agreement; zero data retention available in Data Controls) | no (provider alias) | **primary** for GPT-OSS 120B |
| **NVIDIA build** | `openai/gpt-oss-120b` and many open models | ≈ 40 RPM; no published daily cap; credit system removed in 2025 | no | not established | no | secondary; "evaluation, not production" use is in scope for benchmarking, but read the terms |
| **OpenRouter** | `openai/gpt-oss-120b:free` and other `:free` models | 20 RPM, **50 RPD** unless $10 was ever purchased | no | depends on the upstream provider | no | low quota; a source of model diversity |
| **Google AI Studio** | Gemini Flash family (free tier) | per project, shown in AI Studio; reports range 20–1,500 RPD | no | **yes**: unpaid-tier content can improve Google products, with human review (outside EEA/CH/UK) | no | public dev items only |
| **Mistral** | small/open models (free plan) | visible only in the admin console | no | **yes by default**; opt-out in privacy settings | no | public dev items only, or opt out first |
| **GitHub Models** | several hosted models (public preview) | ≈ 50–150 RPD, 8k in / 4k out tokens per request | no | not established | no | model diversity; short context |
| **Ollama (local)** | any open-weight model that fits the GPU | hardware only | no | no | yes (by digest) | already in use; downloading new models needs approval |
| ~~Cerebras~~ | — | one-time $5 trial credit, card required | **yes** | — | — | **excluded** |

## Notes per criterion

- **Real model identity.** Hosted IDs are provider aliases (for example
  `openai/gpt-oss-120b`), not immutable weights. The provider can change the
  served version, quantisation or system prompt silently. DOGAN records the
  spec and the date of every run. Cross-day comparisons must be read with
  this in mind (a threat to H10 and replication).
- **Version pinning.** Only local models (Ollama digest) are truly pinned.
  For hosted models, include a fixed "canary" set of items in every run
  day; drift shows up as a change on the canaries.
- **Benchmark terms.** No provider found forbids evaluating its models on
  third-party benchmarks. Publishing results is normal practice, but check
  each provider's terms for restrictions on publishing comparative results
  before the release.
- **Training on inputs.** This is the main integrity risk for a benchmark:
  items sent to a training provider can leak into future models. Hence
  ZERO_COST_POLICY rule 6.

## Where to get the keys (all free, no card)

| Provider | Key page | Environment variable |
|---|---|---|
| Groq | https://console.groq.com/keys | `GROQ_API_KEY` |
| NVIDIA | https://build.nvidia.com/ (sign in → "Get API Key") | `NVIDIA_API_KEY` |
| OpenRouter | https://openrouter.ai/keys | `OPENROUTER_API_KEY` |
| Google AI Studio | https://aistudio.google.com/apikey | `GEMINI_API_KEY` |
| Mistral | https://console.mistral.ai/api-keys | `MISTRAL_API_KEY` |
| GitHub Models | https://github.com/settings/tokens (fine-grained token with "Models" read) | `GITHUB_TOKEN` |

## Sources (third-party, 2026-11)

- Groq: [fireplexity.org](https://fireplexity.org/groq-free-tier/), [klymentiev.com](https://klymentiev.com/blog/groq-pricing), data terms [humla.team](https://humla.team/blog/groq-data-retention-policy)
- OpenRouter: [openrouter.ai/pricing](https://openrouter.ai/pricing), [utilengine.com](https://utilengine.com/blog/openrouter-free-models/)
- Gemini: [ai.google.dev rate limits](https://ai.google.dev/gemini-api/docs/rate-limits), data use [ampm-aiops.com](https://ampm-aiops.com/en/guides/gemini-free-tier-data-tradeoff-2026/)
- NVIDIA: [freellms.org](https://www.freellms.org/providers/nvidia-nim), [klymentiev.com](https://klymentiev.com/blog/nvidia-nim-free-credits)
- Mistral: [aifreeapi.com](https://www.aifreeapi.com/en/posts/mistral-api-free-tier), [shieldra.ai](https://www.shieldra.ai/ai-vendors/mistral-la-plateforme)
- Cerebras: [benchlm.ai](https://benchlm.ai/free-tier/cerebras), [agentdeals.dev](https://agentdeals.dev/vendor/cerebras)
- GitHub Models: [getaitools.dev](https://getaitools.dev/service/github-models), [toolchew.com](https://toolchew.com/en/review-github-models-2026/)
