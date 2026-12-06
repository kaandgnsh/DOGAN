import itertools

import pytest

from dogan.core.types import Outcome
from dogan.universes.xfer import (
    StructuralTransfer,
    distinguishing_depth,
    reachable,
)

G = StructuralTransfer()
P = {"S": 4, "A": 2, "Dd": 2}


def test_refinement_depth_and_minimality():
    # two states with same label and same successors are indistinguishable -> not minimal
    m = (((0, 1), (0, 1)), (0, 0))
    assert distinguishing_depth(m) is None
    m2 = (((1, 0), (0, 1)), (0, 1))
    assert distinguishing_depth(m2) == 0 and reachable(m2)


def test_declared_features_exact_and_deterministic():
    inst = G.sample(P, "x")
    m = G._machine_of(inst)
    assert len(m[1]) == 4 and distinguishing_depth(m) == 2 and reachable(m)
    assert G.sample(P, "x").content_hash() == inst.content_hash()


def test_triple_shares_structure_across_surfaces_only():
    learn, same, other = G.sample_triple(P, "t")
    key = lambda i: (i.hidden["delta"], i.hidden["lambda"])  # noqa: E731
    assert key(learn) == key(same)
    assert learn.public["surface"] == "tokens" and same.public["surface"] == "colors"
    assert key(other) != key(same)
    assert set(same.public["actions"]) <= {"north", "east", "south", "west"}


def test_verify_and_observe():
    inst = G.sample(P, "v")
    good = list(inst.hidden["answers"])
    assert G.verify(inst, good) is Outcome.SUCCESS
    labs = inst.public["labels"]
    bad = good[:]
    bad[0] = next(lab for lab in labs if lab != bad[0])
    assert G.verify(inst, bad) is Outcome.FAIL
    assert G.verify(inst, good[:-1]) is Outcome.INVALID_INTERFACE
    q = G.queries(inst)[0]
    assert G.observe(inst, q)[-1] == good[0]
    assert G.observe(inst, ["nope"]) is None and G.observe(inst, []) is None


def test_feasibility_grid():
    bad = []
    for s, a in itertools.product(range(2, 7), (2, 3)):
        for dd in range(0, max(0, s - 2) + 1):
            if dd == 0 and s > 3:
                continue
            try:
                G.sample({"S": s, "A": a, "Dd": dd}, "feas")
            except ValueError:
                bad.append((s, a, dd))
    assert bad == []  # every cell allowed by check_params is sampleable
    for impossible in ({"S": 3, "A": 2, "Dd": 2}, {"S": 5, "A": 2, "Dd": 0}):
        with pytest.raises(ValueError):
            G.sample(impossible, "x")
