from collections import Counter
from itertools import product

from dogan.core.splits import (
    apply_skin,
    assign_split,
    hrd_skin,
    hrd_skin_map,
    hrd_structure_signature,
)
from dogan.universes.hrd import HiddenRuleDiscovery, HiddenRuleDiscoverySet, depth, run

G = HiddenRuleDiscovery()
P = {"A": 4, "V": 3, "R": 3, "D": 2}


def test_assign_split_deterministic_and_proportional():
    names = [assign_split(f"k{i}", "salt-v1") for i in range(4000)]
    assert names == [assign_split(f"k{i}", "salt-v1") for i in range(4000)]
    c = Counter(names)
    assert 0.35 < c["test"] / 4000 < 0.45 and 0.15 < c["development"] / 4000 < 0.25
    assert names != [assign_split(f"k{i}", "other-salt") for i in range(4000)]


def test_skin_is_isomorphic_and_consistent():
    for seed in ("a", "b", "c"):
        inst = G.sample(P, seed)
        sk = hrd_skin(inst, "s1")
        rules = [tuple(r) for r in sk.hidden["rules"]]
        # answers of the skinned instance are what its own program computes
        assert [list(run(rules, tuple(q), 3)) for q in sk.hidden["queries"]] == sk.hidden["answers"]
        assert depth(rules) == P["D"]
        assert sk.hidden != inst.hidden  # a real surface change
        assert hrd_structure_signature(sk) == hrd_structure_signature(inst)
        # the whole function is conjugate: skin(F(x)) == F'(skin(x)) on every input
        orig = [tuple(r) for r in inst.hidden["rules"]]
        perm, shift = hrd_skin_map(inst, "s1")
        for x in product(range(3), repeat=4):
            lhs = apply_skin(run(orig, x, 3), perm, shift, 3)
            rhs = list(run(rules, tuple(apply_skin(x, perm, shift, 3)), 3))
            assert lhs == rhs


def test_structure_signature_separates_different_structures():
    sigs = {hrd_structure_signature(G.sample(P, f"s{i}")) for i in range(40)}
    assert len(sigs) > 5  # many structure classes exist at this cell


def test_set_grammar_skin_rotates_assignments_and_preserves_structure():
    gen = HiddenRuleDiscoverySet()
    inst = gen.sample(P, "set-skin")
    seed = next(f"s{i}" for i in range(20) if hrd_skin_map(inst, f"s{i}")[1])
    perm, shift = hrd_skin_map(inst, seed)
    skinned = hrd_skin(inst, seed)
    assert hrd_structure_signature(skinned) == hrd_structure_signature(inst)
    for x in product(range(P["V"]), repeat=P["A"]):
        answer = gen.observe(inst, x)
        assert answer is not None
        actual = gen.observe(skinned, apply_skin(x, perm, shift, P["V"]))
        assert actual == tuple(apply_skin(answer, perm, shift, P["V"]))
