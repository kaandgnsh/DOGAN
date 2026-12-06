# Volunteer Evaluation Protocol

For researchers who have their own model access or compute and want to run
DOGAN on systems we cannot reach. Status: ready to use locally; distributed
after the founder approves the public release.

## What a volunteer runs

```sh
uv sync --group dev
uv run --group dev pytest                      # environment check: all tests must pass
uv run dogan families
uv run dogan run --family hrd --model <spec> \
    --param A=3 --param V=3 --param R=2 --param D=1 \
    --items 30 --budget 8 --seed-prefix volunteer-<name>-hrd \
    --out results-<name>-hrd.jsonl --yes
uv run dogan verify results-<name>-hrd.jsonl  # self-check before sending
```

The model spec can be any provider: `ollama:`, `anthropic:`, `openai:`,
`openai-compat:<url>#<model>`, or `free:` endpoints. The volunteer uses their
own keys. DOGAN never receives them.

## What is sent back

Only the JSONL file. Each line contains:
- family, generator version, parameters, seed, instance id;
- the outcome, the final answer and the full transcript;
- token counts, prompt and harness versions, platform and Python version;
- the model spec.

No keys, no personal data.

## What we can verify, and what we cannot

| Check | How | Guarantee |
|---|---|---|
| The items are genuine DOGAN items | `dogan verify` re-derives each instance from (family, version, params, seed) and compares the instance id | **strong**: a fabricated or edited item is detected |
| The outcome is scored correctly | `dogan verify` re-scores the recorded final answer | **strong**: an edited outcome is detected |
| The answer came from the stated model | not verifiable from the file alone | **none**. Mitigations: (1) transcripts are inspected for consistency; (2) a second volunteer re-runs a random subset with the same seeds, and agreement is reported; (3) results are labelled "volunteer-reported" |
| The experiment conditions were respected (budget, no tools) | the transcript shows every turn; the budget is enforced by the harness | **medium**: a modified harness could fake transcripts. Volunteers state the DOGAN version they used, and the release pins it with a hash |

## Integrity rules

- Volunteers use public development seeds only (`--seed-prefix volunteer-...`).
  Private test items are never distributed.
- Results enter `EXPERIMENT_REGISTRY.md` labelled **volunteer-reported**,
  with the volunteer's name only with consent, and are never pooled with
  first-party runs without saying so.
- Failed and partial runs are reported too.
