# DOGAN Project Charter

- **Project:** DOGAN — **Dynamic Open-ended General Ability Navigator**
  (*Human-independent Machine Intelligence Evaluation*)
- **Academic title:** DOGAN: Beyond Human Baselines — An Open-Ended Framework
  for Measuring Machine Intelligence
- **Technical names:** `DOGAN` (brand, repository), `dogan` (Python import),
  `dogan-benchmark` (distribution)
- **Founder:** Kaan Doğan (independent researcher)
- **Started:** 2026-11-28
- **Status:** research prototype, pre-v0.1. Nothing in this repository is a
  validated measurement standard.

Note on the expansion: "General Ability" names the *aim*. It is not a claim
that DOGAN measures general intelligence; that claim stays untested until H7
(RD-023).

## Purpose

To build and *validate* a protocol and reference implementation that
estimates the capabilities of AI systems on generated, solver-certified
environments. Human performance is never used to scale, normalise or cap the
measurement.

## Philosophy (revised in M01, see RD-001)

> AI capability should be measured by what a system can discover, learn,
> generalise and verifiably achieve under declared resources and novel
> conditions, not by how closely it resembles human behaviour. Human
> performance is not an upper bound on machine capability.
>
> Every measurement of intelligence is relative to the distribution of tasks
> it samples. DOGAN declares its distributions explicitly and claims nothing
> beyond them.

## Research objective (RD-010)

Test whether **resource-conditioned capacity frontiers on solver-certified
structural difficulty scales**, reported along a **seed / structure /
generator** generalisation hierarchy, predict success on held-out tasks better
than accuracy, instance size and rubric-annotated demands.

## Scope v0.x

In scope:
- three MVP families (`hrd`, `xfer`, `isa`);
- reference agents;
- local models through Ollama;
- statistics engine;
- integrity basics;
- JSON capacity profile.

Out of scope until justified: see `research/methodology/MVP_SCOPE.md`.

## Success criteria

See directive §32. The scientific success criterion for v0.x is the H7/H2/H3
results, whatever their sign, reported with uncertainty.

## Constraints

- Local-first and offline by default.
- No data leaves the machine without explicit approval.
- No paid API calls, publication, push, account creation or e-mail without
  explicit approval.
- No system-wide installs or root actions.
- Private test seeds never go into Git.
- No AI tool is listed as an author. AI assistance is disclosed per venue
  policy.

## Licensing (RD-008)

Code: Apache-2.0. Documentation and public benchmark data: CC-BY-4.0 (to be
applied when the first public data is released). Private test material:
unpublished.
