"""Run the paired HRD experience-validity pilot on public development items."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from itertools import product
from pathlib import Path

import numpy as np
from exp025_h2_control import sample_group

from dogan.adapters.registry import make_client
from dogan.adapters.zero_cost import QuotaExhausted, ZeroCostViolation
from dogan.agents.llm_core import HARNESS_VERSION
from dogan.agents.llm_families import PROMPT_VERSIONS
from dogan.cli import _episode
from dogan.core.canon import canonical_json, sha256_hex
from dogan.core.rng import DetRNG
from dogan.core.types import Instance, Outcome
from dogan.universes.hrd import HiddenRuleDiscovery

PARAMS = {"A": 4, "V": 3, "R": 2, "D": 1}
SALT = "exp027-public-development"
CONDITIONS = ("k0", "k3")
ITEMS = 30
BUDGET = 8
CONTEXT_VERSION = "1"


def experience(gen: HiddenRuleDiscovery, inst: Instance) -> list[dict[str, str]]:
    space = product(range(PARAMS["V"]), repeat=PARAMS["A"])
    test_queries = {tuple(x) for x in gen.queries(inst)}
    query_count = inst.public["n_queries"]
    width = BUDGET + query_count
    rng = DetRNG(f"exp027/experience/{inst.instance_id}")
    inputs = rng.sample([x for x in space if x not in test_queries], 3 * width)
    episodes = []
    for start in range(0, len(inputs), width):
        batch = inputs[start:start + width]
        outputs = [gen.observe(inst, x) for x in batch]
        episodes.append({"experiments": list(zip(batch[:BUDGET], outputs[:BUDGET], strict=True)),
                         "queries": batch[BUDGET:], "correct_answers": outputs[BUDGET:]})
    return [{"role": "user", "content": "Here are three solved practice episodes. Each "
             "experiment is an input/output pair, followed by the practice queries and "
             "their verified answers.\n" + json.dumps(episodes)},
            {"role": "assistant", "content": "I will use the practice examples when helpful."}]


def summarize(records: dict[tuple[str, str], dict], instances: list[Instance]) -> dict:
    complete = [inst.instance_id for inst in instances
                if all((inst.instance_id, arm) in records for arm in CONDITIONS)]
    result = {"completed_pairs": len(complete), "planned_pairs": ITEMS}
    if not complete:
        return result
    outcomes = {arm: np.array([records[item, arm]["outcome"] == Outcome.SUCCESS for item in complete],
                              dtype=int) for arm in CONDITIONS}
    delta = outcomes["k3"] - outcomes["k0"]
    rng = DetRNG("exp027/paired-bootstrap")
    n = len(complete)
    draws = np.array([[rng.randbelow(n) for _ in range(n)] for _ in range(2000)])
    result.update(k0_wins=int(outcomes["k0"].sum()), k3_wins=int(outcomes["k3"].sum()),
                  gain=float(delta.mean()), ci95_paired=np.percentile(delta[draws].mean(axis=1), [2.5, 97.5]).tolist(),
                  experience_validity_on_complete_pilot=bool(n == ITEMS and delta.mean() > 0))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true", help="validate the public inputs without calling a model")
    mode.add_argument("--model", help="ollama:<model> or free:<provider>/<model>")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--yes", action="store_true", help="approve sending development prompts to a remote provider")
    args = parser.parse_args()
    gen = HiddenRuleDiscovery()
    instances = [sample_group(gen, PARAMS, f"exp027-{i}", "seen", SALT) for i in range(ITEMS)]
    contexts = {inst.instance_id: experience(gen, inst) for inst in instances}
    if args.plan:
        print(json.dumps({"items": len(instances), "unique_items": len(contexts),
                          "demonstrations_per_matched_item": 3, "planned_model_episodes": 2 * ITEMS}))
        return 0
    remote = args.model.startswith("free:")
    if not remote and not args.model.startswith("ollama:"):
        parser.error("choose a local Ollama or confirmed free model")
    if args.out is None:
        parser.error("--out is required for checkpointing a model run")
    if remote and not args.yes:
        print("This sends public HRD practice examples and queries to the free provider. "
              "Use --yes to proceed.", file=sys.stderr)
        return 3

    try:
        client = make_client(args.model, allow_remote=remote, split="development")
        config = {"experiment": "EXP-027", "model": client.spec, "family": gen.id,
                  "generator_version": gen.version, "params": PARAMS, "budget": BUDGET,
                  "split": "development", "harness_version": HARNESS_VERSION,
                  "prompt_version": PROMPT_VERSIONS.get(gen.id, "1"), "context_version": CONTEXT_VERSION}
        expected = {(inst.instance_id, arm): sha256_hex(canonical_json(contexts[inst.instance_id] if arm == "k3" else []))
                    for inst in instances for arm in CONDITIONS}
        records = {}
        if args.out.exists():
            for line in args.out.read_text().splitlines():
                if not line.strip():
                    continue
                row = json.loads(line)
                key = (row["instance_id"], row["condition"])
                if (key in records or key not in expected or row["context_digest"] != expected[key]
                        or any(row.get(k) != value for k, value in config.items())):
                    raise ValueError(f"checkpoint has a duplicate or mismatched episode: {key}")
                records[key] = row
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("a") as out:
            for i, inst in enumerate(instances):
                arms = CONDITIONS if i % 2 == 0 else CONDITIONS[::-1]
                for arm in arms:
                    key = (inst.instance_id, arm)
                    if key in records:
                        continue
                    context = contexts[inst.instance_id] if arm == "k3" else []
                    started_at = datetime.now(UTC).isoformat()
                    row = _episode(gen.id, gen, inst, client, BUDGET, context_prefix=context)
                    row.update(**config, condition=arm, seed=inst.seed, instance_id=inst.instance_id,
                               context_digest=expected[key], started_at=started_at)
                    print(json.dumps(row), file=out, flush=True)
                    records[key] = row
    except QuotaExhausted as exc:
        print(json.dumps(summarize(records, instances)), flush=True)
        print(f"paused: {exc}", file=sys.stderr)
        return 4
    except (ValueError, TypeError, KeyError, OSError, ZeroCostViolation) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(summarize(records, instances)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
