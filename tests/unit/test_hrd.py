import pytest

from dogan.core.types import Outcome
from dogan.universes.hrd import HiddenRuleDiscovery, all_live, depth, run

G = HiddenRuleDiscovery()
P = {"A": 4, "V": 3, "R": 3, "D": 2}


def test_run_and_depth_semantics():
    rules = [(0, 1, 1, 1), (1, 2, 2, 1)]  # rule 2 reads attr 1, which rule 1 writes -> depth 2
    assert depth(rules) == 2
    assert run(rules, (1, 1, 0), 3) == (1, 2, 1)  # rule 1 fires, enables rule 2
    assert run(rules, (0, 1, 0), 3) == (0, 1, 0)
    assert depth([(0, 0, 1, 1), (2, 0, 1, 1)]) == 1


def test_dead_rule_detected():
    assert all_live([(0, 1, 1, 1)], 2, 3)
    assert not all_live([(0, 2, 1, 1), (0, 2, 1, 2)], 2, 3)  # +1 then +2: identity
    assert not all_live([(0, 1, 1, 1), (0, 1, 1, 1)], 2, 2)  # jointly dead pair


def test_sample_is_deterministic_and_seed_sensitive():
    a, b = G.sample(P, "s1"), G.sample(P, "s1")
    assert a.content_hash() == b.content_hash()
    assert G.sample(P, "s2").content_hash() != a.content_hash()


def test_declared_features_are_exact():
    inst = G.sample(P, "x")
    rules = [tuple(r) for r in inst.hidden["rules"]]
    assert len(rules) == P["R"] and depth(rules) == P["D"]
    assert all_live(rules, P["A"], P["V"])
    assert inst.certificate.n_steps_upper == 3 ** 4
    assert inst.certificate.p_win_random == pytest.approx(3.0 ** (-4 * 5))
    assert "rules" not in inst.public and "answers" not in inst.public


def test_verify_outcomes():
    inst = G.sample(P, "v")
    good = [list(G.observe(inst, q)) for q in G.queries(inst)]
    assert G.verify(inst, good) is Outcome.SUCCESS
    bad = [row[:] for row in good]
    bad[0][0] = (bad[0][0] + 1) % 3
    assert G.verify(inst, bad) is Outcome.FAIL
    assert G.verify(inst, "nonsense") is Outcome.INVALID_INTERFACE
    assert G.verify(inst, good[:-1]) is Outcome.INVALID_INTERFACE
    assert G.verify(inst, [[True] * 4] * 5) is Outcome.INVALID_INTERFACE


def test_observe_rejects_malformed():
    inst = G.sample(P, "o")
    assert G.observe(inst, [0, 0, 0]) is None
    assert G.observe(inst, [0, 0, 0, 3]) is None
    assert G.observe(inst, [0, 0, 0, 2]) is not None


def test_param_validation():
    with pytest.raises(ValueError):
        G.sample({"A": 4, "V": 3, "R": 2, "D": 3}, "s")
    with pytest.raises(ValueError):
        G.sample({"A": 9, "V": 3, "R": 2, "D": 1}, "s")
    with pytest.raises(ValueError):
        G.sample({"A": 4, "V": 3, "R": 2}, "s")


def test_set_grammar_generator_level_variant():
    from dogan.agents.harness import run_episode
    from dogan.agents.hrd_reference import MeetInTheMiddleSearch, StateSearch
    from dogan.universes.hrd import HiddenRuleDiscoverySet, run_set
    gs = HiddenRuleDiscoverySet()
    inst = gs.sample({"A": 3, "V": 3, "R": 2, "D": 1}, "set")
    assert inst.generator_id == "hrd-set" and inst.public["grammar_id"] == "set"
    rules = [tuple(r) for r in inst.hidden["rules"]]
    assert [list(run_set(rules, tuple(q), 3)) for q in gs.queries(inst)] == inst.hidden["answers"]
    assert list(gs.observe(inst, [0, 0, 0])) == list(run_set(rules, (0, 0, 0), 3))
    # information-matched references adapt to the disclosed grammar
    assert run_episode(gs, inst, StateSearch("x", max_len=2), 27).outcome is Outcome.SUCCESS
    m = MeetInTheMiddleSearch("x", max_len=2)
    assert run_episode(gs, inst, m, 27).outcome is Outcome.SUCCESS  # exact fallback
