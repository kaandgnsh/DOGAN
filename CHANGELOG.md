# Changelog

## Unreleased

- Complete the paper draft for arXiv: related work, scoped abstract and
  pilot statements, AI-use disclosure, code and DOI links, and a test that
  fails while placeholders remain.
- Add an offline Hugging Face export of the public development split with
  verified reference answers, a contamination canary, and a dataset card.
- Record the Zenodo DOIs of the v0.1.0 Research Preview (concept
  10.5281/zenodo.24905054, version 10.5281/zenodo.24905055) in CITATION.cff
  and the READMEs.

## [0.1.0rc1] — Research Preview

- Publish the scoped reference results for HRD rule count, ISA certified
  optimal program length, and xfer latent state count.
- Include frozen protocol v0.1, the preview scope errata, and offline tools
  for reproducing the deterministic results.
- Bundle the free model registry with the Python package and include a
  Turkish research summary alongside the English documentation.

### Added
- 2026-11-28: M00 project setup, M01 literature review (101 machine-verified
  sources), novelty analysis, hypothesis critique, measurement protocol draft
  0.1, MVP scope, roadmap, risk register.
- 2026-11-28 (second pass): full-text reading notes for 7 core works; explanatory
  IRT/AIG sources; C1/C2 reframed; amalgamation null; ARC-derived acceptance
  criteria; construct-validity checklist; ORCID added to CITATION.cff;
  AI-assistance disclosure made explicit.
- 2026-11-29: M02 closed (SIM-001/002), protocol v0.1 frozen, M04 started: package skeleton, DetRNG, commit-reveal, hrd v1 generator, 19 tests.
- 2026-11-29: hrd reference agents + harness (EXP-003); Ollama adapter (local-only) and Core-category LLM agent for hrd with fake-client tests; EXP-004 pilot script with game/Ollama guards.
- 2026-11-29: frontier estimator moved into the package (censored, AD-007); EXP-005 first frontier fits; frozen protocol restored and hash-pinned, amendments in ERRATA_v0.1.md.
- 2026-11-29: StateSearch reference agent (prefix merging, vote-exact vs brute force).
