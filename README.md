# DOGAN

**Dynamic Open-ended General Ability Navigator**
*Human-independent Machine Intelligence Evaluation*

Academic title: **DOGAN: Beyond Human Baselines — An Open-Ended Framework for
Measuring Machine Intelligence**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24905054.svg)](https://doi.org/10.5281/zenodo.24905054)

[Türkçe](README.tr.md)

> **Status: research prototype, v0.1.0 Research Preview.** The CLI runs from
> this checkout.
> Reference-agent experiments and model pilots are recorded in the experiment
> registry. DOGAN remains an experimental measurement instrument.

## Idea

Most AI evaluations ask how a system compares with humans or with a fixed
set of human-written questions. DOGAN asks what a system can **discover,
learn, generalise and verifiably achieve** in environments that are new to
it, under declared resources. Human performance may be collected as auxiliary
data. It is never used to scale, normalise or cap the measurement.

Every intelligence score depends on the distribution of tasks it samples (No
Free Lunch; Leike & Hutter 2015). DOGAN therefore states its task families
explicitly and claims nothing beyond them.

## Why

Results can be valid without human comprehension (formally verified and
petabyte-scale machine proofs), and human play is not a ceiling (self-play
systems). Yet one superhuman skill is not general intelligence (adversarial
policies beat superhuman Go AIs). See `research/MOTIVATING_CASES.md`.

## Research question (v0.x)

Do **resource-conditioned capacity frontiers** on **solver-certified
structural difficulty scales**, reported along a **seed → structure →
generator** generalisation hierarchy, predict success on held-out tasks
better than plain accuracy, instance size, or rubric-annotated task demands?

If they do not, the project will report that.

## What exists now

| Area | Content |
|---|---|
| `research/LITERATURE_REVIEW.md` | review organised by research question |
| `research/NOVELTY_ANALYSIS.md` | what is prior art, what may be new, how each claim can fail |
| `research/PRIOR_ART_MATRIX.csv` | prior work and review depth |
| `research/SOURCE_VERIFICATION.md` | reference resolution against arXiv and Crossref |
| `research/hypotheses/HYPOTHESES.md` | H1–H10, restated so they can be falsified |
| `protocols/PROTOCOL_v0.1.md` | frozen research protocol v0.1 (not a validated standard) |
| `protocols/VALIDITY_CHECKLIST.md` | Bean et al. construct-validity checklist mapped to DOGAN |
| `research/methodology/` | theory draft, MVP scope, M02 review |
| `research/experiments/` | SIM-001/002 simulation studies (frontier recovery, interval coverage, amalgamation null) |
| [Experiment registry](EXPERIMENT_REGISTRY.md) | reference validation, empirical pilots, and failed runs |
| `docs/milestones/` | roadmap, risks, milestone reports |

## Code (pre-alpha)

Three generated environment families, each with exact verification,
certificates and reference agents:

| family | what the system must do | difficulty features |
|---|---|---|
| `hrd` Hidden Rule Discovery | find hidden rewrite rules by experiment, predict unseen inputs | attributes, values, rules R, composition depth D |
| `isa` Algorithmic Discovery | learn an unknown instruction set by running programs, then write a program for a target function | registers, opcodes, certified optimum length O |
| `xfer` Structural Transfer | learn a hidden state machine; the same structure reappears under a different surface | states, actions, distinguishing depth |
| `hrd-set` | generator-level holdout for `hrd`: same interface, different rule grammar | as `hrd` |

Generalisation splits (`dogan.core.splits`): salted deterministic split
assignment, structure-preserving skins (proven conjugate on every input) and
structure signatures for structure-disjoint holdouts.

Any LLM can be evaluated through one model-spec string:

```sh
uv run dogan families
uv run dogan run --family hrd --model ollama:<model> \
    --param A=3 --param V=3 --param R=2 --param D=1 --items 10 --budget 8 --out run.jsonl
uv run dogan run --family xfer --model anthropic:claude-opus-5-5 \
    --param S=4 --param A=2 --param Dd=1 --allow-remote          # states what is sent; add --yes
uv run dogan run --family isa --model "openai-compat:http://127.0.0.1:8000/v1#<model>" \
    --param K=3 --param N=3 --param O=2
```

Providers: `ollama:`, `anthropic:` (official SDK, `pip install 'dogan-benchmark[anthropic]'`),
`openai:`, and any OpenAI-compatible server (`openai-compat:<url>#<model>`).
Remote providers are off unless `--allow-remote` is given. Every episode logs
provider-reported tokens, refusals, malformed turns and the run environment.
`dogan free list` shows the bundled free-provider registry, including OpenRouter.

Build an installable package from the checkout with `uv build`. The source
distribution contains the runtime package and its metadata. The full checkout
includes the benchmark evidence and reproducibility scripts.

```sh
uv run --group dev pytest
scripts/reproduce.sh [--full]      # re-run deterministic experiments, compare with committed results
```

The reproduction script runs in a temporary copy. With the development
dependencies already installed, `scripts/reproduce.sh --python .venv/bin/python`
can use that interpreter without downloading packages.

## Research Preview scope

The Research Preview reports reference frontiers along three tested paths.
HRD varies rule count, ISA varies certified optimal program length, and
xfer varies hidden state count. The fixed parameters and tested budgets are
in the protocol amendment. [Research Preview scope](protocols/ERRATA_v0.1.md#research-preview-scope)

## Pilot findings

- Reference agents discriminate along the tested hrd and ISA paths, and
  on selected xfer v2 cells. A larger xfer sample shows declining success
  across the tested adjacent difficulty levels. [hrd (EXP-006b)](research/experiments/EXP-006b.md) · [ISA (EXP-013b)](research/experiments/EXP-013.md) · [xfer (EXP-019)](research/experiments/EXP-019.md) · [C4 follow-up (EXP-029)](research/experiments/EXP-029.md)
- The ISA verifier rejected all example-matching programs with a recorded
  counterexample in the follow-up audit. [EXP-022](research/experiments/EXP-022.md)
- Local model pilots report substantial floor effects on the tested cells.
  The OpenRouter frontier pilot remains pending. [Local pilot (EXP-014)](research/experiments/EXP-014.md) · [OpenRouter pilot (EXP-016)](research/experiments/EXP-016.md)

## Reproduce the checks

```sh
python3 -I scripts/verify_sources.py      # re-verify every reference (network: arXiv, Crossref)
uv run scripts/lcb_threshold_power.py     # EXP-000: sample-size dependence of the LCB capacity rule
```

## Licence

The code is licensed under Apache-2.0. Project-authored documentation and
public benchmark data are licensed under CC BY 4.0. [Licence notices](NOTICE)

## Citation

See `CITATION.cff`.

## Author

Kaan Doğan, independent researcher.
