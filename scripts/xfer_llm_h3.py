"""EXP-012: H3 with LLMs on xfer v2 — matched vs placebo vs scratch on the SAME test item.

Experience = a complete exploration log (every action sequence of length <= 3 and the
labels observed) of a machine on the "tokens" surface, shown in context before the test
episode on the "colors" surface. Conditions (EXP-009 design, RD-027):
  matched  log of the same machine as the test item
  placebo  log of an unrelated machine with equal declared features
  scratch  no log
Run:  uv run --with-editable . scripts/xfer_llm_h3.py --model <spec> [--items 20] [--budget 6]
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from itertools import product
from pathlib import Path

from dogan.adapters.registry import make_client
from dogan.agents.llm_core import HARNESS_VERSION
from dogan.agents.llm_families import PROMPT_VERSIONS, LlmXferAgent
from dogan.agents.xfer_reference import run_xfer_episode
from dogan.universes.xfer import StructuralTransferV2

OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "results"
PARAMS = {"S": 3, "A": 2, "Dd": 1}


def exploration_log(gen: StructuralTransferV2, inst: object) -> list[dict[str, str]]:
    acts = inst.public["actions"]  # type: ignore[attr-defined]
    lines = []
    for k in (1, 2, 3):
        for seq in product(acts, repeat=k):
            lines.append(f"{list(seq)} -> {gen.observe(inst, list(seq))}")  # type: ignore[arg-type]
    text = ("Earlier you explored a system of this kind, presented with different names "
            f"(actions {acts}, labels {inst.public['labels']}). "  # type: ignore[attr-defined]
            "The full log of that exploration (action sequence -> labels after each "
            "action, always from the initial state):\n" + "\n".join(lines) +
            "\nThe system you will now test may or may not be the same system under new names.")
    return [{"role": "user", "content": text},
            {"role": "assistant", "content": "Understood. I will use this if it helps."}]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--items", type=int, default=20)
    ap.add_argument("--budget", type=int, default=6)
    ap.add_argument("--allow-remote", action="store_true")
    a = ap.parse_args()
    client = make_client(a.model, allow_remote=a.allow_remote)
    gen = StructuralTransferV2()
    safe = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in client.spec)
    path = OUT / f"EXP-012-{safe}.jsonl"
    with path.open("w") as fh:
        for i in range(a.items):
            learn, same, other = gen.sample_triple(PARAMS, f"exp012-{i}")
            for cond, prefix in (("matched", exploration_log(gen, learn)),
                                 ("placebo", exploration_log(gen, other)),
                                 ("scratch", [])):
                agent = LlmXferAgent(client, context_prefix=prefix)
                t0 = time.monotonic()
                r = run_xfer_episode(gen, same, agent, a.budget)
                fh.write(json.dumps({
                    "model": client.spec, "condition": cond, "item": i, "budget": a.budget,
                    "outcome": r.outcome.value, "queries_correct": r.queries_correct,
                    "malformed_turns": agent.malformed_turns, "refusals": agent.refusals,
                    "prompt_tokens": agent.prompt_tokens, "output_tokens": agent.output_tokens,
                    "prompt_version": PROMPT_VERSIONS["xfer"], "harness_version": HARNESS_VERSION,
                    "platform": platform.platform(), "seconds": round(time.monotonic() - t0, 1),
                    "instance_id": same.instance_id}) + "\n")
                fh.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
