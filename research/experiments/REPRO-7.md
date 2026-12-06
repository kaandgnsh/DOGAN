# REPRO-7 — Expanded deterministic reproduction coverage

Completed 2026-12-06 using isolated working copies and the installed
development dependencies. All 49 deterministic output comparisons selected
by the current `scripts/reproduce.sh --full` were exercised in batches.

| Segment | Outputs compared | Evidence |
|---|---:|---|
| Current quick suite | 30 | REPRO-6. All 86 tests, Ruff and mypy passed |
| Historical HRD and ISA reference runs | 12 | EXP-003-A4, EXP-003-wide, EXP-006 frontier, EXP-003-mitm, EXP-006b frontier, EXP-007, EXP-008 and its frontier, EXP-013/013b and their frontiers |
| Additional full-only audits | 3 | EXP-023 CSV and JSON from the long run, and independent byte-for-byte EXP-032 comparison |
| Acceptance and simulation tail | 4 | EXP-010 acceptance, SIM-001, SIM-002 and SIM-003 from separate isolated runs |

The first long invocation stopped after the historical reference runs. Its
EXP-010 invocation discarded the JSON written to stdout, leaving no output
file for the comparator. The runner now captures stdout for EXP-010 and
SIM-001/002. Those branches were exercised independently with the same
comparators. No uninterrupted run of the corrected full command was recorded.

The archived SIM-001 record omitted the Part C coupling setting. Adding the
frozen script's default of 2.5 made the regenerated JSON byte-identical to
the archived record. SIM-002 and SIM-003 matched byte-for-byte. The accepted
historical HRD comparisons log any extra diagnostic columns and ignore
wall-clock fields under the repository's documented comparator.

To run the whole suite as one command:

```sh
bash scripts/reproduce.sh --full --python .venv/bin/python
```

Without `--python`, the script installs the lockfile's development environment
in its temporary copy. The comparison never writes to the original evidence
directory. Archived real-model scores are summarized deterministically from
their logs. New model inference is outside this reproduction check.
