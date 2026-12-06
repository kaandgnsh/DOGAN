# DOGAN Publication Quality Gate

Defined 2026-11-29 (founder delegated the definition). Each tier unlocks
specific platforms. Every criterion is a check that can fail, with its
evidence location. A tier passes only when **all** its rows are `met`.
Nothing is published, pushed or submitted without the founder's explicit
approval, even after a tier passes.

Status values: `met`, `open`, `blocked` (needs a founder decision or
resources).

## Tier P0 — private GitHub mirror (backup and collaboration; not public)

| # | Criterion | Evidence | Status |
|---|---|---|---|
| P0.1 | All tests, ruff and mypy pass | `scripts/reproduce.sh --python .venv/bin/python` | met (86 tests in an isolated checkout copy, 2026-12-05) |
| P0.2 | No secrets, private seeds or personal data in history | `git log -p` scan for keys/emails; private seeds outside repo (AD-005) | met (historical scan passed; 2026-12-05 candidate-tree scan also found no matches for local seed/nonce values or checked credential patterns) |
| P0.3 | Licence, NOTICE, CITATION.cff valid | `cffconvert --validate` | met |
| P0.4 | README states prototype status and scopes the evidence to experiments | README.md, README.tr.md | met |

## Tier P1 — public GitHub `v0.1.0 Research Preview` + Zenodo DOI

| # | Criterion | Evidence | Status |
|---|---|---|---|
| P1.1 | P0 passed | — | met |
| P1.2 | ≥ 3 generator families pass the acceptance criteria on the Research Preview paths (MVP_SCOPE 1–8, amendment E3) | `docs/milestones/M05_REPORT.md`, RD-044 | met on the scoped reference paths; broader feature validation is open in the research program |
| P1.3 | Discriminant gate (RD-022) passed for each family on its declared valid range | EXP-006b (hrd v1), EXP-013b (isa v4), EXP-018/019 (xfer v2) | met on the E3 paths and tested budgets |
| P1.4 | Real model results on ≥ 2 models, with intervals and failure analysis, on every family | EXP-004, EXP-011, EXP-012, EXP-034 | met for two local-model pilots on hrd v1, isa v3 and xfer v2. EXP-034 supplies per-cell intervals and separates invalid episodes from failed answers |
| P1.5 | Interval method validated or explicitly labelled (RV-2) | SIM-003 | met (profile likelihood, coverage 0.947–0.960) |
| P1.6 | Quantitative DOGAN findings in the READMEs trace to the experiment registry | README pilot links, EXP-000, `tests/unit/test_paper_claims.py` | met for the current READMEs |
| P1.7 | Failed and negative results are listed, not removed | EXPERIMENT_REGISTRY | met |
| P1.8 | One-command reproduction of deterministic results in an isolated workspace | `research/experiments/REPRO-7.md`, EXP-035, `scripts/reproduce.sh --full` | met across verified batches (51/51, including two EXP-035 outputs). The tail of the corrected runner was verified separately after fixing stdout capture |
| P1.9 | SECURITY.md, CONTRIBUTING.md, GOVERNANCE.md present | repo root | met (2026-11-29) |
| P1.11 | Third-party text licensing: publisher abstracts must not be published | `verify_sources.py`; the reviewed candidate has 80 nonempty abstracts, all mapped to arXiv in `sources.tsv`. The staged source has a per-file SHA-256 manifest for comparison with the single-commit release history | met for the local release candidate |
| P1.10 | Private test seeds committed (hashes) but not revealed | commit-reveal manifest | met (50 commitments in protocols/PRIVATE_SEED_COMMITMENTS.json; secrets outside the repo; `scripts/private_seed_manifest.py check` 50/50, 2026-11-29) |

## Tier P2 — arXiv preprint + Hugging Face public dev set

| # | Criterion | Evidence | Status |
|---|---|---|---|
| P2.1 | P1 passed | Local Research Preview candidate meets the P1 readiness checks | met |
| P2.2 | Within-system hypothesis tests run and reported whatever their outcome: H2, H3, H4 (incl. the amalgamation null), H6, H9 | M11 report | open |
| P2.3 | Paper draft where every empirical claim has a claim ID → registry entry | `paper/CLAIMS.md`, `tests/unit/test_paper_claims.py` (claims must be supported and registered; no placeholders remain) | met (2026-12-06) |
| P2.4 | Related work covers ADeLe, ARC-AGI-3, METR, Embretson/LLTM as prior art, at full-text depth | PRIOR_ART_MATRIX | met (hernandez2010anytime read in full text, 2026-11-29) |
| P2.5 | AI-use disclosure written per arXiv's current policy (verified at submission time) | paper §8 (significant AI use reported, AI not an author, author responsibility; arXiv policy checked 2026-12-06) | text met; the founder must read the full paper before submission so the responsibility statement is true |
| P2.6 | arXiv endorsement arranged if needed, and category chosen from content | outreach notes | open |
| P2.7 | Public dev set on HF contains **no** private-split material; dataset card states limitations | `scripts/export_hf_dev.py`, `publication/huggingface/README.md`, `tests/unit/test_export_hf_dev.py` (AD-025) | met for the export; upload pending |

## Tier P3 — OpenReview submission and institutional outreach

| # | Criterion | Evidence | Status |
|---|---|---|---|
| P3.1 | P2 passed | — | open |
| P3.2 | External validity (H7) tested across ≥ 20 systems | M12 | blocked (OQ-4: needs a cloud-budget decision) |
| P3.3 | At least one independent researcher has reviewed the method (feedback logged) | publication/outreach | open |
| P3.4 | Independent replication of the headline numbers (third party or clean CI) | M17 | open |
| P3.5 | Venue rules checked at submission time (double-blind anonymity vs public repo/arXiv, concurrent-submission policy) | submission notes | open |

## Current verdict (2026-12-06)

The prototype packages build and all selected deterministic comparisons
pass in isolated batches. The scoped Research Preview candidate passes
all P1 checks. The local single-commit release repository and bundle match
the reviewed snapshot. The root commit captures the pre-commit review
status. External publication requires separate founder approval.
