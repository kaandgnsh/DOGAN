# Risk Register (v0.1, 2026-11-28)

| ID | Risk | Severity | Likelihood | Mitigation | Owner |
|---|---|---|---|---|---|
| R1 | Too few evaluated systems for H1/H5/H7/H10 (a single-researcher setup runs only a few local LLMs) | Critical | certain without budget | classical/RL agents for instrument validation; small open-weight models; later an approved cloud budget; collaborations | founder decision |
| R2 | Core contribution (C1) turns out no better than ADeLe or size baselines | High | medium | this is a legitimate result; report it; pivot to methodology/integrity contribution | research |
| R3 | Prior art found in full-text review subsumes C1/C2 | High | medium | complete the full-text pass before M03; reshape if needed | research |
| R4 | Generator overfitting by frontier labs once generators are public | High | high in the long run | held-out generator split; private generator variants; commit-reveal; versioning | integrity |
| R5 | Local 9B models score near zero everywhere (floor effect), so nothing is measurable | High | medium | include very easy difficulty levels; verify that references span the scale; report floors as such | research |
| R6 | Verifier bugs produce false successes | High | medium | adversarial candidate sets, property tests, oracle cross-checks | engineering |
| R7 | Budget accounting not comparable across providers (hidden reasoning tokens) | Medium | high | provider-reported usage only; flag unverifiable usage | protocol |
| R8 | Consumer-hardware limits (VRAM, RAM) slow M11 | Medium | high | small n per cell, adaptive design, long unattended runs; record hardware in run metadata | engineering |
| R9 | Name collision or trademark issue for "DOGAN" | Low | low | PyPI `dogan`, `dogan-eval`, `dogan-benchmark` free and no GitHub repo matched (2026-11-28). Common surname. No trademark search done | founder |
| R10 | Over-claiming in outreach damages credibility | High | medium | quality gate §31; claim IDs tied to evidence | founder + research |
| R11 | AI-generated content in the paper violates venue policies | Medium | medium | follow each venue's AI-use disclosure rules; human-authored final text; AI never listed as author | founder |
| R12 | Single-person project with no external review | High | high | seek early methodological feedback, clearly labelled as a prototype (allowed exception in §31) | founder |
