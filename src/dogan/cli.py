"""`dogan` command line. One entry point for every family and every model provider.

    dogan families
    dogan models                                    # models on the local Ollama endpoint
    dogan run --family hrd --model ollama:<m> --param A=3 --param V=3 --param R=2 --param D=1 \
              --items 10 --budget 8 [--out results.jsonl] [--allow-remote --yes] [--json]

Remote providers (anthropic:, openai:, remote openai-compat:) need --allow-remote; the
command then states what will be sent and stops unless --yes is given.
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from datetime import UTC, datetime
from socket import gaierror
from typing import Any
from urllib.error import URLError

from dogan import __version__
from dogan.adapters.ollama import OllamaClient
from dogan.adapters.registry import make_client
from dogan.adapters.zero_cost import (
    QuotaExhausted,
    ZeroCostViolation,
    confirm,
    is_confirmed,
    load_registry,
)
from dogan.agents.harness import run_episode
from dogan.agents.isa_reference import run_isa_episode
from dogan.agents.llm_core import HARNESS_VERSION
from dogan.agents.llm_families import PROMPT_VERSIONS, LlmIsaAgent, LlmXferAgent
from dogan.agents.llm_hrd import LlmHrdAgent
from dogan.agents.xfer_reference import run_xfer_episode
from dogan.core.types import Outcome
from dogan.universes.hrd import HiddenRuleDiscovery, HiddenRuleDiscoverySet
from dogan.universes.isa import AlgorithmicDiscoveryV4
from dogan.universes.xfer import StructuralTransferV2

FAMILIES: dict[str, Any] = {
    "hrd": HiddenRuleDiscovery(),
    "hrd-set": HiddenRuleDiscoverySet(),
    "isa": AlgorithmicDiscoveryV4(),
    "xfer": StructuralTransferV2(),
}


def _families() -> list[dict[str, Any]]:
    return [{"id": g.id, "version": g.version,
             "features": [{"name": f.name, "kind": f.kind, "range": [f.low, f.high]}
                          for f in g.features]} for g in FAMILIES.values()]


def _episode(family: str, gen: Any, inst: Any, client: Any, budget: int,
             context_prefix: list[dict[str, str]] | None = None) -> dict[str, Any]:
    r: Any
    agent: Any = (LlmHrdAgent(client) if family in ("hrd", "hrd-set") else
                  LlmIsaAgent(client) if family == "isa" else LlmXferAgent(client))
    if context_prefix is not None:
        agent.context_prefix = context_prefix
    captured: dict[str, Any] = {}
    inner_solve = agent.solve

    def solve(*args: Any, **kw: Any) -> Any:  # keep the final answer for `dogan verify`
        captured["answer"] = inner_solve(*args, **kw)
        return captured["answer"]

    agent.solve = solve
    if family in ("hrd", "hrd-set"):
        r = run_episode(gen, inst, agent, budget)
    elif family == "isa":
        r = run_isa_episode(gen, inst, agent, budget)
    else:
        r = run_xfer_episode(gen, inst, agent, budget)
    prompt_version = PROMPT_VERSIONS.get(family, "1")
    return {"outcome": r.outcome.value, "experiments_used": r.experiments_used,
            "distinct_experiments": r.distinct_experiments,
            "prompt_version": prompt_version, "harness_version": HARNESS_VERSION,
            "malformed_turns": agent.malformed_turns, "refusals": agent.refusals,
            "prompt_tokens": agent.prompt_tokens, "output_tokens": agent.output_tokens,
            "answer": captured.get("answer"), "transcript": agent.transcript}


def cmd_run(a: argparse.Namespace) -> int:
    gen = FAMILIES[a.family]
    params = {}
    for kv in a.param:
        k, _, v = kv.partition("=")
        params[k] = int(v)
    try:
        gen.check_params(params)
        client = make_client(a.model, allow_remote=a.allow_remote, split=a.split)
    except (ValueError, ImportError, ZeroCostViolation) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not isinstance(client, OllamaClient) and not a.yes:
        cost = ("within its free quota (ZeroCostGuard; stops when the quota ends)"
                if a.model.startswith("free:") else "this may be billed")
        print(f"About to send {a.items} {a.family} episodes (up to {a.budget + 4} turns each) "
              f"of generated puzzle prompts and the replies to {a.model}: {cost}. "
              "Re-run with --yes to proceed.", file=sys.stderr)
        return 3
    env = {"dogan": __version__, "platform": platform.platform(),
           "python": platform.python_version(), "model": client.spec}
    run_config = {"model": client.spec, "family": a.family, "generator_version": gen.version,
                  "params": params, "budget": a.budget, "split": a.split,
                  "prompt_version": PROMPT_VERSIONS.get(a.family, "1"),
                  "harness_version": HARNESS_VERSION}
    done: set[str] = set()
    if a.out:
        try:
            with open(a.out) as fh:
                for n, line in enumerate(fh, 1):
                    if not line.strip():
                        continue
                    record = json.loads(line)
                    if not isinstance(record, dict) or not isinstance(
                        record.get("instance_id"), str
                    ):
                        raise ValueError(f"line {n}: expected an episode with an instance_id")
                    # Checkpoints written before split metadata used development by default.
                    record.setdefault("split", "development")
                    for key, value in run_config.items():
                        if record.get(key) != value:
                            raise ValueError(f"line {n}: {key} differs from the current run")
                    done.add(record["instance_id"])
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as exc:
            print(f"error: cannot resume {a.out}: {exc}", file=sys.stderr)
            return 2
    out = open(a.out, "a") if a.out else None
    wins = 0
    skipped = 0
    paused = None
    try:
        for i in range(a.items):
            seed = f"{a.seed_prefix}-{i}"
            inst = gen.sample(params, seed)
            if inst.instance_id in done:
                skipped += 1
                continue
            started_at = datetime.now(UTC).isoformat()
            t0 = time.monotonic()
            try:
                rec = _episode(a.family, gen, inst, client, a.budget)
            except QuotaExhausted as exc:
                paused = str(exc)
                break
            except (URLError, TimeoutError) as exc:
                if isinstance(exc, URLError) and isinstance(exc.reason, gaierror):
                    print("error: DNS lookup for the model endpoint failed. Check DNS and outbound "
                          f"network access in this execution environment: {exc.reason}",
                          file=sys.stderr)
                else:
                    print(f"error: model request failed: {exc}", file=sys.stderr)
                return 2
            rec.update(env, **run_config, item=i, seed=seed, instance_id=inst.instance_id,
                       started_at=started_at,
                       seconds=round(time.monotonic() - t0, 1))
            wins += rec["outcome"] == Outcome.SUCCESS.value
            if out:
                out.write(json.dumps(rec) + "\n")
                out.flush()
    finally:
        if out:
            out.close()
    summary = {"family": a.family, "model": client.spec, "params": params, "budget": a.budget,
               "items": a.items, "success_this_run": wins, "skipped_done": skipped,
               "paused": paused}
    print(json.dumps(summary) if a.json else
          f"{client.spec} on {a.family} {params} B={a.budget}: {wins} successes this run"
          + (f"; PAUSED ({paused}) - rerun the same command later to resume" if paused else ""))
    return 4 if paused else 0


def cmd_verify(path: str) -> int:
    """Re-derive every instance from (family, version, params, seed), check its id, and
    re-score the recorded answer. Detects edited outcomes, fabricated items and version
    mix-ups. It cannot prove which model produced an answer (see the volunteer protocol)."""
    ok = bad = 0
    with open(path) as fh:
        for n, line in enumerate(fh, 1):
            if not line.strip():
                continue
            rec = json.loads(line)
            gen = FAMILIES.get(rec.get("family", ""))
            problems = []
            if gen is None or gen.version != rec.get("generator_version"):
                problems.append("unknown family or generator version")
            else:
                inst = gen.sample(rec["params"], rec["seed"])
                if inst.instance_id != rec.get("instance_id"):
                    problems.append("instance id does not match its seed")
                elif rec.get("outcome") != Outcome.INVALID_INTERFACE.value or \
                        rec.get("answer") is not None:
                    if gen.verify(inst, rec.get("answer")).value != rec.get("outcome"):
                        problems.append("recorded outcome differs from re-scoring")
            if problems:
                bad += 1
                print(f"line {n}: " + "; ".join(problems))
            else:
                ok += 1
    print(f"{ok} records verified, {bad} with problems")
    return 0 if bad == 0 else 5


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="dogan", description=__doc__.split("\n")[0])
    ap.add_argument("--version", action="version", version=f"dogan {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("families", help="list generator families and their features")
    sub.add_parser("models", help="list models on the local Ollama endpoint")
    ve = sub.add_parser("verify", help="re-derive items and re-score a results JSONL file")
    ve.add_argument("path")
    fr = sub.add_parser("free", help="zero-cost endpoints: list, or confirm one as free")
    fr.add_argument("action", choices=["list", "confirm"])
    fr.add_argument("provider", nargs="?")
    fr.add_argument("model", nargs="?")
    fr.add_argument("--note", default="checked limits in the provider console")
    r = sub.add_parser("run", help="evaluate a model on fresh items of one family")
    r.add_argument("--family", choices=sorted(FAMILIES), required=True)
    r.add_argument("--model", required=True, help="model spec, e.g. ollama:<m>, anthropic:<m>")
    r.add_argument("--param", action="append", default=[], help="feature=value (repeat)")
    r.add_argument("--items", type=int, default=10)
    r.add_argument("--budget", type=int, default=8)
    r.add_argument("--seed-prefix", default="dogan-run")
    r.add_argument("--out")
    r.add_argument("--allow-remote", action="store_true")
    r.add_argument("--yes", action="store_true")
    r.add_argument("--json", action="store_true")
    r.add_argument("--split", default="development",
                   help="item split; private splits are refused for providers that may train")
    a = ap.parse_args(argv)
    if a.cmd == "families":
        print(json.dumps(_families(), indent=1))
        return 0
    if a.cmd == "verify":
        return cmd_verify(a.path)
    if a.cmd == "free":
        if a.action == "list":
            for p in load_registry()["providers"]:
                for m in p["models"]:
                    ok = "confirmed" if is_confirmed(p["id"], m["model_id"]) else "NOT confirmed"
                    print(f"free:{p['id']}/{m['model_id']}  [{ok}]  key: {p['key_env']} "
                          f"({p['signup_url']})  trains_on_inputs={p['trains_on_inputs']}")
            return 0
        if not (a.provider and a.model):
            print("usage: dogan free confirm <provider> <model>", file=sys.stderr)
            return 2
        try:
            confirm(a.provider, a.model, a.note)
        except ZeroCostViolation as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(f"confirmed free:{a.provider}/{a.model}")
        return 0
    if a.cmd == "models":
        try:
            print("\n".join(OllamaClient("probe").list_models()))
        except OSError:
            print("no local Ollama endpoint reachable", file=sys.stderr)
            return 2
        return 0
    return cmd_run(a)


if __name__ == "__main__":
    sys.exit(main())
