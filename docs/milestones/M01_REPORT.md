# M00 + M01 Report — 2026-11-28

## Work done

**M00.**
- Local Git repository created.
- Charter, decision logs, state files and risk register.
- Licence (Apache-2.0, founder-approved).
- Name check: PyPI `dogan`, `dogan-eval` and `dogan-benchmark` are free. No
  GitHub repository matched "dogan benchmark".

**M01.**
- 101 references machine-verified against arXiv and Crossref (plus two
  official landing pages). The verifier caught 5 errors in the reviewer's own
  first list: two wrong or retitled titles, one wrong DOI, one
  non-Crossref DOI and one registry typo.
- Literature review organised by research question.
- Prior-art matrix with 25 rows and 22 attributes.
- Related-work draft, gap table and novelty analysis.
- First-pass critique of H1–H10, measurement protocol draft 0.1, MVP scope
  and experiment plan.

## Files

See `git show --stat` of the first commit.

## Scientific decisions

RD-001 … RD-012 (`RESEARCH_DECISIONS.md`). The most consequential ones:
- RD-003: the frontier estimator is changed.
- RD-002: the L0–L9 ladder is withdrawn.
- RD-010: the research question is reframed.

## Tests run and real results

| Check | Result |
|---|---|
| `python3 -I scripts/verify_sources.py` | VERIFIED 101, MISMATCH 0, NOT_FOUND 0 |
| `uv run scripts/lcb_threshold_power.py` (EXP-000) | reproduces F1 numbers; built-in self-check passes |
| Software tests | none. No product code exists yet (AD-002) |

## Failures and corrections

- First verification run: 4 MISMATCH and 1 NOT_FOUND. All were fixed and
  recorded in `sources.tsv`.
- METR 2026 sensitivity figures (35–100%) come from a search-engine summary
  of METR's note, not from a full reading. Review depth: abstract.

## Independent-reviewer mode (AI self-critique; **not** independent review)

| Area | Finding | Severity | Status |
|---|---|---|---|
| Novelty | Most directive ideas are prior art (Hernández-Orallo & Dowe 2010; ADeLe; METR; ARC-AGI-3). Remaining candidates C1–C3 are combinations whose value is unproven | High | open; addressed by H7 design |
| Mathematical soundness | The LCB-threshold capacity rule depends on n | Critical | resolved in design (RD-003); needs simulation check in M09 |
| Construct validity | 15 dimensions are unsupported; "intelligence" is unmeasured as such | High | resolved by scope (RD-005); claims restricted |
| Statistical validity | Population analyses are impossible with 2 models | Critical | **open, needs a resourcing decision (OQ-4)** |
| Literature rigor | The review is abstract-level | High | open; full-text pass of 14 core works before M03 |
| Practical usefulness | Unknown until M11 | — | — |
| Integrity/security | Design only; nothing implemented | Medium | M10 |

Two Critical items: one is resolved in design, and one is an open
resourcing decision. M01 is therefore **complete at the abstract level only**.
M02 may start. M03 must not freeze the protocol until the full-text pass and
OQ-1 are done.

## Risks

`docs/milestones/RISKS.md` (R1 Critical).

## Known limitations

`KNOWN_LIMITATIONS.md`.

## Conditions to proceed

- To M02: met.
- To M03: full-text review of the core works; explanatory-IRT review (OQ-1);
  Bean et al. checklist adopted.

## Addendum — second pass (2026-11-28)

- Full-text or targeted reads: ARC-AGI-3, ADeLe, METR, Bean et al.
  (checklist), Reasoning Gym, Burnell et al., Kapoor et al. Claims were
  checked in the text for Legg & Hutter, Leike & Hutter, Chollet, Miller and
  Waudby-Smith & Ramdas. Notes are in `research/literature/notes/`.
- The verifier now covers 107 sources, with 6 explanatory-IRT/AIG works
  added (all VERIFIED).
- Findings that changed the design: RD-013 … RD-016. OQ-1 is answered;
  OQ-9 and OQ-10 are opened.
- The M03 gate artefact exists: `protocols/VALIDITY_CHECKLIST.md` (28 Bean et
  al. items mapped).
- Blocked: the Hernández-Orallo & Dowe 2010 full text (no automated access;
  manual download requested).
- Reviewer-mode update: Novelty stays **High** and is now sharper. The
  candidate contribution is narrow and testable: computed vs rubric demands
  on the same items. No new Critical items.
