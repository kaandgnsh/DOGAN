# Security and Benchmark-Integrity Policy

DOGAN treats two kinds of report as security issues:

1. **Software vulnerabilities**: sandbox escapes, code execution through
   generated content, leaks of credentials or private seeds.
2. **Benchmark-integrity issues**: any way a tested system can obtain a
   score it did not earn. Examples:
   - reading hidden instance state;
   - predicting private seeds;
   - exploiting a verifier bug;
   - tampering with budget accounting;
   - recognising generator output well enough to bypass the task.

## Reporting

Report privately through the repository's GitHub security advisory feature
("Report a vulnerability"). Do not open a public issue for integrity problems:
disclosure before a fix can invalidate published results. Include the
generator id and version, parameters, seed (if public) and a minimal
reproduction.

## Handling

- Confirmed integrity issues are fixed by a **new generator or protocol
  version**. Old versions are never edited silently.
- Affected results are marked in `EXPERIMENT_REGISTRY.md`.
- Reporters are credited in `CHANGELOG.md` unless they ask not to be.

## Scope notes

- Private test seeds are never stored in this repository (commit-reveal,
  AD-005).
- Model adapters never log API keys. Remote providers are disabled unless
  explicitly allowed.
