from hypothesis import given, settings
from hypothesis import strategies as st

from dogan.universes.hrd import HiddenRuleDiscovery, all_live, depth

G = HiddenRuleDiscovery()


@st.composite
def params(draw):
    a = draw(st.integers(2, 5))
    v = draw(st.integers(3, 4))  # V=2 has known infeasible cells (docs/milestones/M04_REPORT.md)
    r = draw(st.integers(1, 4))
    d = draw(st.integers(1, r))
    return {"A": a, "V": v, "R": r, "D": d}


@settings(max_examples=60, deadline=None)
@given(params(), st.text(min_size=1, max_size=12))
def test_generated_instances_honour_declared_features(p, seed):
    inst = G.sample(p, seed)
    rules = [tuple(r) for r in inst.hidden["rules"]]
    assert len(rules) == p["R"] and depth(rules) == p["D"] and all_live(rules, p["A"], p["V"])
    assert G.sample(p, seed).content_hash() == inst.content_hash()
    answers = [list(G.observe(inst, q)) for q in G.queries(inst)]
    assert answers == inst.hidden["answers"]
