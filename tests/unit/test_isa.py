import pytest

from dogan.core.types import Outcome
from dogan.universes.isa import INPUTS, AlgorithmicDiscovery, execute, shortest_length

G = AlgorithmicDiscovery()
P = {"K": 3, "N": 3, "P": 3}


def _planted(inst):
    names = inst.public["opcodes"]
    return [[names[o], d, s] for o, d, s in inst.hidden["planted"]]


def test_deterministic_and_seed_sensitive():
    assert G.sample(P, "a").content_hash() == G.sample(P, "a").content_hash()
    assert G.sample(P, "b").content_hash() != G.sample(P, "a").content_hash()


def test_planted_program_verifies_and_certificate_is_consistent():
    for seed in ("s1", "s2", "s3"):
        inst = G.sample(P, seed)
        assert G.verify(inst, _planted(inst)) is Outcome.SUCCESS
        opt = inst.certificate.optimum
        assert opt is None or 2 <= opt <= P["P"]
        assert set(inst.public) >= {"opcodes", "registers"} and "ops" not in inst.public


def test_target_not_trivial():
    inst = G.sample(P, "nt")
    tgt = inst.hidden["target"]
    assert len(set(tgt)) > 1
    assert tgt != [x[0] for x in INPUTS] and tgt != [x[1] for x in INPUTS]


def test_optimum_is_exact_minimum():
    inst = G.sample({"K": 2, "N": 2, "P": 3}, "opt")
    ops = [tuple(o) for o in inst.hidden["ops"]]
    opt = shortest_length(ops, 2, tuple(inst.hidden["target"]), 5)
    assert opt == inst.certificate.optimum or inst.certificate.optimum is None
    # no program one instruction shorter exists (exhaustive recheck)
    from itertools import product
    instrs = [(o, d, s) for o in range(2) for d in range(2) for s in range(2)]
    short = int(opt) - 1
    for prog in product(instrs, repeat=short):
        assert [execute(ops, list(prog), x, 2)[0] for x in INPUTS] != inst.hidden["target"]


def test_verify_and_experiment_interfaces():
    inst = G.sample(P, "if")
    good = _planted(inst)
    assert G.quality(inst, good) == pytest.approx(inst.certificate.optimum / len(good))
    assert G.verify(inst, []) is Outcome.FAIL
    assert G.verify(inst, [["zzz", 0, 0]]) is Outcome.INVALID_INTERFACE
    assert G.verify(inst, [[good[0][0], 0, 9]]) is Outcome.INVALID_INTERFACE
    assert G.verify(inst, good * 5) is Outcome.INVALID_INTERFACE  # longer than L_MAX
    assert G.run_program(inst, good, [1, 2]) is not None
    assert G.run_program(inst, good, [1, 9]) is None


def test_v2_targets_certified_optimum():
    from dogan.universes.isa import AlgorithmicDiscoveryV2
    g = AlgorithmicDiscoveryV2()
    for o in (2, 3):
        inst = g.sample({"K": 3, "N": 3, "O": o}, f"v2-{o}")
        assert inst.certificate.optimum == o and inst.generator_version == "2"
        assert o <= len(inst.hidden["planted"]) <= o + 2
        assert g.verify(inst, _planted(inst)) is Outcome.SUCCESS
    assert g.sample({"K": 3, "N": 3, "O": 2}, "d").content_hash() == \
        g.sample({"K": 3, "N": 3, "O": 2}, "d").content_hash()
    with pytest.raises(ValueError):
        g.sample({"K": 3, "N": 3, "O": 5}, "x")


def test_v3_two_targets_shared_isa():
    from dogan.agents.isa_reference import InferAndSearch, examples, run_isa_episode
    from dogan.universes.isa import AlgorithmicDiscoveryV3
    g = AlgorithmicDiscoveryV3()
    inst = g.sample({"K": 3, "N": 3, "O": 2}, "v3")
    names = inst.public["opcodes"]
    progs = [[[names[o], d, s] for o, d, s in p] for p in inst.hidden["planted_all"]]
    assert len(progs) == 2 and inst.hidden["targets"][0] != inst.hidden["targets"][1]
    assert g.verify(inst, progs) is Outcome.SUCCESS
    assert g.verify(inst, progs[::-1]) is Outcome.FAIL
    assert g.verify(inst, progs[:1]) is Outcome.INVALID_INTERFACE
    assert len(examples(inst)) == 2
    res = run_isa_episode(g, inst, InferAndSearch("t", probes=12), budget=36)
    assert res.outcome in (Outcome.SUCCESS, Outcome.FAIL)


def test_v4_fast_certifier_matches_and_extends_range():
    from dogan.universes.isa import AlgorithmicDiscoveryV4, shortest_length, shortest_length_np
    g = AlgorithmicDiscoveryV4()
    inst = g.sample({"K": 3, "N": 3, "O": 3}, "v4")
    ops = [tuple(o) for o in inst.hidden["ops"]]
    for t in inst.hidden["targets"]:
        assert shortest_length_np(ops, 3, tuple(t), 5) == shortest_length(ops, 3, tuple(t), 5) == 3
    assert inst.generator_version == "4" and g.features[-1].high == 6
