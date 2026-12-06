# Governance

- **Maintainer and decision owner:** Kaan Doğan (founder). Scientific
  decisions are logged in `RESEARCH_DECISIONS.md` and technical ones in
  `ARCHITECTURE_DECISIONS.md`. Both logs are append-only and dated.
- **Protocol changes** need a new protocol version or an errata entry, plus
  a decision-log entry. Results always state the protocol and generator
  versions they used.
- **Versioning:** generators carry their own version strings. Package
  releases follow `0.x` research-preview numbering until the publication
  quality gate (`publication/QUALITY_GATE.md`) and independent replication
  are passed. Nothing is called a "standard" before that.
- **Conflicts of interest:**
  - Contributors affiliated with an evaluated model's developer disclose it.
  - Such contributors do not decide on generator families or private splits
    used to evaluate that developer's models.
- **Authorship** of papers follows actual contribution, recorded in
  `CONTRIBUTIONS.md`. AI tools are never authors.
