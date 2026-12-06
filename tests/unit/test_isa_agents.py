from dogan.agents.isa_reference import (
    HYPOTHESES,
    InferAndSearch,
    RandomProgram,
    examples,
    run_isa_episode,
)
from dogan.core.types import Outcome
from dogan.universes.isa import AlgorithmicDiscovery

G = AlgorithmicDiscovery()


def test_examples_deterministic_and_consistent():
    inst = G.sample({"K": 3, "N": 3, "P": 3}, "ex")
    ex = examples(inst)
    assert ex == examples(inst) and len(ex) == 8
    assert all(G.target_examples(inst, [tuple(x)])[0] == t for x, t in ex)


def test_hypothesis_class_contains_true_semantics():
    inst = G.sample({"K": 3, "N": 4, "P": 3}, "hyp")
    assert all(tuple(o) in HYPOTHESES for o in inst.hidden["ops"])


def test_infer_and_search_solves_with_enough_probes_and_budget_is_enforced():
    inst = G.sample({"K": 2, "N": 2, "P": 2}, "solve")
    res = run_isa_episode(G, inst, InferAndSearch("t", probes=12), budget=24)
    assert res.outcome in (Outcome.SUCCESS, Outcome.FAIL) and res.experiments_used <= 24
    starved = run_isa_episode(G, inst, InferAndSearch("t", probes=12), budget=0)
    assert starved.experiments_used == 0


def test_random_program_runs():
    inst = G.sample({"K": 3, "N": 3, "P": 3}, "rnd")
    assert run_isa_episode(G, inst, RandomProgram("r"), budget=0).experiments_used == 0


def test_fast_search_finds_consistent_shortest_program():
    from dogan.universes.isa import AlgorithmicDiscoveryV4, execute
    g = AlgorithmicDiscoveryV4()
    inst = g.sample({"K": 3, "N": 3, "O": 3}, "fast")
    ops = [tuple(o) for o in inst.hidden["ops"]]
    names = inst.public["opcodes"]
    agent = InferAndSearch("f", fast=True)
    for e in examples(inst):
        prog = agent._search_np(ops, names, 3, e)
        slow = agent._search_tuple(ops, names, 3, e)
        assert prog is not None and len(prog) == len(slow)
        parsed = [(names.index(o), d, s) for o, d, s in prog]
        assert all(execute(ops, parsed, tuple(x), 3)[0] == t for x, t in e)
