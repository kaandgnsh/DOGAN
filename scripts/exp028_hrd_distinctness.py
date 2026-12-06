"""Measure shared solver size and behavior across the two HRD grammars."""

from __future__ import annotations

import argparse
import ast
import csv
import inspect
import io
import json
import tokenize
from itertools import product
from pathlib import Path

from dogan.agents.harness import run_episode
from dogan.core.rng import DetRNG
from dogan.core.types import Outcome
from dogan.universes.hrd import HiddenRuleDiscovery, HiddenRuleDiscoverySet, run, run_set

RESULTS = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"
A, V, R, BUDGET, ITEMS = 3, 3, 2, 8, 40


# The following functions are the counted solver. Keep their dependencies explicit.
def _search(public, budget, experiment, get_queries, seed, runner, min_k):
    a, v = public["A"], public["V"]
    space = list(product(range(v), repeat=a))
    probes = DetRNG(seed).sample(space, min(budget, len(space)))
    observed = {x: experiment(list(x)) for x in probes}
    rules = [(c, q, t, k) for c, q, t, k in product(range(a), range(v), range(a), range(min_k, v))
             if c != t]
    program = next((p for length in range(3) for p in product(rules, repeat=length)
                    if all(runner(p, x, v) == value for x, value in observed.items())), ())
    return [list(observed[x] if x in observed else runner(program, x, v))
            for x in map(tuple, get_queries())]


def increment(public, budget, experiment, get_queries, seed):
    return _search(public, budget, experiment, get_queries, seed, run, 1)


def assignment(public, budget, experiment, get_queries, seed):
    return _search(public, budget, experiment, get_queries, seed, run_set, 0)


def shared(public, budget, experiment, get_queries, seed):
    is_set = public.get("grammar_id") == "set"
    return _search(public, budget, experiment, get_queries, seed, run_set if is_set else run, int(not is_set))


def compact_bytes(source: str) -> int:
    tree = ast.parse(source)
    text = []
    indent = 0
    line_start = True
    previous = None
    words = (tokenize.NAME, tokenize.NUMBER)
    for token in tokenize.generate_tokens(io.StringIO(ast.unparse(tree) + "\n").readline):
        kind, value = token.type, token.string
        if kind == tokenize.INDENT:
            indent += 1
        elif kind == tokenize.DEDENT:
            indent -= 1
        elif kind == tokenize.NEWLINE:
            text.append("\n")
            line_start, previous = True, None
        elif kind not in (tokenize.NL, tokenize.ENDMARKER, tokenize.COMMENT):
            if line_start:
                text.append(" " * indent)
                line_start = False
            if previous in words and kind in words:
                text.append(" ")
            text.append(value)
            previous = kind
    compact = "".join(text)
    if ast.dump(ast.parse(compact)) != ast.dump(tree):
        raise ValueError("compact solver differs from source at the AST level")
    return len(compact.encode("utf-8"))


def size(*parts, include_sampler: bool) -> int:
    sources = []
    if include_sampler:
        parts = (DetRNG, *parts)
    for part in parts:
        tree = ast.parse(inspect.getsource(part))
        node = tree.body[0]
        if isinstance(node, ast.ClassDef):
            used = {"__init__", "_bytes", "randbelow", "shuffle", "sample"}
            node.body = [member for member in node.body
                         if not isinstance(member, ast.FunctionDef) or member.name in used]
        for definition in ast.walk(node):
            if isinstance(definition, ast.FunctionDef):
                definition.returns = None
                for arg in definition.args.args:
                    arg.annotation = None
            if isinstance(definition, (ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(definition):
                definition.body.pop(0)
        sources.append(ast.unparse(tree))
    imports = "from itertools import product\n"
    imports += "import hashlib\n" if include_sampler else "from dogan.core.rng import DetRNG\n"
    return compact_bytes(imports + "\n".join(sources))


class Agent:
    name = "exp028"

    def __init__(self, solve, seed: str) -> None:
        self.policy = solve
        self.seed = seed
        self.answers = None

    def solve(self, public, budget, experiment, get_queries):
        self.answers = self.policy(public, budget, experiment, get_queries, self.seed)
        return self.answers


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=RESULTS)
    args = parser.parse_args()

    parts = {"increment": (run, _search, increment), "assignment": (run_set, _search, assignment),
             "shared": (run, run_set, _search, shared)}
    sizes = {name: size(*defs, include_sampler=True) for name, defs in parts.items()}
    dependency_sizes = {name: size(*defs, include_sampler=False) for name, defs in parts.items()}
    separate = sizes["increment"] + sizes["assignment"]
    rows = []
    cells = {}
    for gen, matched, wrong in ((HiddenRuleDiscovery(), increment, assignment),
                                (HiddenRuleDiscoverySet(), assignment, increment)):
        for depth in (1, 2):
            cell_rows = []
            for i in range(ITEMS):
                seed = f"exp028-{gen.id}-D{depth}-{i}"
                inst = gen.sample({"A": A, "V": V, "R": R, "D": depth}, seed)
                matched_agent, shared_agent = Agent(matched, seed), Agent(shared, seed)
                single = run_episode(gen, inst, matched_agent, BUDGET)
                joint = run_episode(gen, inst, shared_agent, BUDGET)
                if joint != single or shared_agent.answers != matched_agent.answers:
                    raise ValueError(f"{seed}: shared search diverged from the matched solver")
                other = run_episode(gen, inst, Agent(wrong, seed), BUDGET)
                cardinality = len({gen.observe(inst, x) for x in product(range(V), repeat=A)})
                cell_rows.append({"family": gen.id, "D": depth, "seed": seed,
                                  "instance_id": inst.instance_id, "image_size": cardinality,
                                  "matched": single.outcome.value, "wrong_grammar": other.outcome.value})
            images = [row["image_size"] for row in cell_rows]
            cells[f"{gen.id}|D{depth}"] = {
                "n": len(cell_rows), "min_image_size": min(images), "max_image_size": max(images),
                "matched_wins": sum(row["matched"] == Outcome.SUCCESS for row in cell_rows),
                "wrong_grammar_wins": sum(row["wrong_grammar"] == Outcome.SUCCESS for row in cell_rows),
            }
            rows.extend(cell_rows)

    summary = {"source_bytes": sizes, "saving": 1 - sizes["shared"] / separate,
               "source_bytes_with_external_sampler": dependency_sizes,
               "measured_witness_disqualifies": 2 * sizes["shared"] <= separate,
               "shared_matches_specialized_items": len(rows), "cells": cells}
    args.out_dir.mkdir(parents=True, exist_ok=True)
    with (args.out_dir / "EXP-028.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (args.out_dir / "EXP-028.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
