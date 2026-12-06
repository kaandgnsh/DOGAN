"""EXP-004: LLM pilot on hrd v1 (floor-effect check, risk R5). Any provider.

--model takes a spec understood by dogan.adapters.registry.make_client:
    ollama:<model>[@think]   anthropic:<model>[@effort]   openai:<model>
    openai-compat:<base_url>#<model>
Remote providers need --allow-remote; the script then states what will be sent
and stops for confirmation unless --yes is given (prompts and answers leave the
machine and may be billed). The run environment (model spec, platform, Python)
is recorded with every episode.

Run:  uv run --with-editable . scripts/hrd_llm_pilot.py --model ollama:<model>
      [--items 10] [--budget 8] [--allow-remote --yes]
Writes research/experiments/results/EXP-004-<model>.jsonl (one line per episode,
including the full transcript) and prints a summary.
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

from dogan.adapters.ollama import OllamaClient
from dogan.adapters.registry import make_client
from dogan.agents.harness import run_episode
from dogan.agents.llm_hrd import LlmHrdAgent
from dogan.core.types import Outcome
from dogan.universes.hrd import HiddenRuleDiscovery

OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "results"
CELLS = [(1, 1), (2, 1), (2, 2)]




def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--items", type=int, default=10)
    ap.add_argument("--budget", type=int, default=8)
    ap.add_argument("--allow-remote", action="store_true")
    ap.add_argument("--yes", action="store_true", help="skip the remote-data confirmation")
    args = ap.parse_args()
    try:
        client = make_client(args.model, allow_remote=args.allow_remote)
    except (ValueError, ImportError) as exc:
        print(f"cannot use {args.model!r}: {exc}", file=sys.stderr)
        return 2
    if isinstance(client, OllamaClient):
        try:
            available = client.list_models()
        except OSError:
            print("Ollama endpoint not reachable at 127.0.0.1:11434", file=sys.stderr)
            return 2
        if client.model not in available:
            print(f"model {client.model!r} not installed; available: {available}", file=sys.stderr)
            return 2
    elif args.allow_remote and not args.yes:
        n = len(CELLS) * args.items
        print(f"About to send {n} episodes (up to {args.budget + 4} turns each) of generated "
              f"puzzle prompts and the model's replies to {args.model}. This may be billed. "
              "Re-run with --yes to proceed.", file=sys.stderr)
        return 3
    gen = HiddenRuleDiscovery()
    OUT.mkdir(parents=True, exist_ok=True)
    safe = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in client.spec)
    path = OUT / f"EXP-004-{safe}.jsonl"
    summary: dict[str, list[int]] = {}
    with path.open("w") as fh:
        for r, d in CELLS:
            for i in range(args.items):
                inst = gen.sample({"A": 3, "V": 3, "R": r, "D": d}, f"exp004-{r}-{d}-{i}")
                agent = LlmHrdAgent(client)
                t0 = time.time()
                res = run_episode(gen, inst, agent, args.budget)
                rec = {"model": client.spec, "platform": platform.platform(),
                       "python": platform.python_version(),
                       "R": r, "D": d, "item": i, "budget": args.budget,
                       "instance_id": inst.instance_id, "outcome": res.outcome.value,
                       "experiments_used": res.experiments_used,
                       "malformed_experiments": res.malformed_experiments,
                       "malformed_turns": agent.malformed_turns, "refusals": agent.refusals,
                       "prompt_tokens": agent.prompt_tokens, "output_tokens": agent.output_tokens,
                       "seconds": round(time.time() - t0, 1), "transcript": agent.transcript}
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                summary.setdefault(f"R{r}D{d}", []).append(res.outcome is Outcome.SUCCESS)
    print(json.dumps({k: f"{sum(v)}/{len(v)}" for k, v in summary.items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
