"""Summarize registered pilot logs without contacting a model or provider."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from scipy.stats import binomtest

from dogan.core.types import Outcome

RESULTS = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"
SYSTEMS = ("gemma4-e4b-sansursuz", "qwen3.5-9b-sansursuz")
EXPECTED = {"hrd": 30, "isa": 10, "xfer": 10}


def read(name: str, expected: int) -> list[dict]:
    rows = [json.loads(line) for line in (RESULTS / name).read_text().splitlines() if line.strip()]
    if len(rows) != expected or len({r["instance_id"] for r in rows}) != expected:
        raise ValueError(f"{name}: wrong row count or duplicate instance IDs")
    if any(row["outcome"] not in set(Outcome) for row in rows):
        raise ValueError(f"{name}: unrecognized outcome")
    return rows


def summarize(rows: list[dict], *, include_interval: bool = True) -> dict:
    outcomes = Counter(r["outcome"] for r in rows)
    wins = outcomes[Outcome.SUCCESS]
    result = {"n": len(rows), "success": wins, "fail": outcomes[Outcome.FAIL],
              "invalid_interface": outcomes[Outcome.INVALID_INTERFACE],
              "malformed_turns": sum(r["malformed_turns"] for r in rows),
              "refusals": sum(r["refusals"] for r in rows)}
    if include_interval:
        ci = binomtest(wins, len(rows)).proportion_ci(method="exact")
        result["success_ci95_exact"] = [float(ci.low), float(ci.high)]
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=RESULTS)
    args = parser.parse_args()
    report = {}
    reasoning_off = {}
    for family, expected in EXPECTED.items():
        for system in SYSTEMS:
            source = {"hrd": f"EXP-004-ollama_{system}_latest.jsonl",
                      "isa": f"EXP-011c-isa-{system}_latest.jsonl",
                      "xfer": f"EXP-011-xfer-{system}_latest.jsonl"}[family]
            rows = read(source, expected)
            model_names = {r["model"] for r in rows}
            if len(model_names) != 1 or not next(iter(model_names)).startswith(f"ollama:{system}:"):
                raise ValueError(f"{source}: inconsistent system identity")
            groups = defaultdict(list)
            for row in rows:
                key = f"R{row['R']}D{row['D']}" if family == "hrd" else ",".join(
                    f"{k}={v}" for k, v in sorted(row["params"].items())
                )
                groups[key].append(row)
            if any(len(cell) != 10 for cell in groups.values()):
                raise ValueError(f"{source}: wrong number of episodes per cell")
            fields = ("generator_version", "harness_version", "prompt_version")
            report[f"{family}|{system}"] = {
                "source": source, "model": next(iter(model_names)),
                "archived_versions": {field: sorted({r[field] for r in rows if r.get(field) is not None})
                                      for field in fields},
                "total_descriptive": summarize(rows, include_interval=False),
                "cells": {k: summarize(v) for k, v in sorted(groups.items())},
            }
            if family == "hrd" and system == SYSTEMS[1]:
                reasoning_off = {r["instance_id"]: r["outcome"] for r in rows}
    paired = read("EXP-004-ollama_qwen3.5-9b-sansursuz_latest_think_on.jsonl", 3)
    transitions = Counter(f"{reasoning_off[row['instance_id']]}→{row['outcome']}" for row in paired)
    report["EXP-004t_paired"] = {"n": len(paired), "outcome_transitions": dict(sorted(transitions.items())),
                                  "reasoning_on_malformed_turns": sum(r["malformed_turns"] for r in paired)}
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "EXP-034.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
