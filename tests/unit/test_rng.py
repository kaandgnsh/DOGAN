from collections import Counter

import pytest

from dogan.core.rng import DetRNG

# Known-answer vector (pinned 2026-11-29). If it changes, every published instance changes:
# never edit it. Change the RNG only as a new class and bump generator versions.
EXPECTED_KAT = [752, 605, 587, 557, 370, 416, 220, 162]


def test_known_answer_vector_is_stable():
    r = DetRNG("dogan-kat")
    assert [r.randbelow(1000) for _ in range(8)] == EXPECTED_KAT


def test_same_seed_same_stream_and_derive_independent_of_order():
    a, b = DetRNG("s"), DetRNG("s")
    assert [a.randint(0, 9) for _ in range(50)] == [b.randint(0, 9) for _ in range(50)]
    r1, r2 = DetRNG("s"), DetRNG("s")
    x1, y1 = r1.derive("x"), r1.derive("y")
    y2, x2 = r2.derive("y"), r2.derive("x")
    assert x1.random() == x2.random() and y1.random() == y2.random()
    assert DetRNG("s").derive("x").random() != DetRNG("s").derive("y").random()


def test_randbelow_roughly_uniform():
    r = DetRNG("uniform")
    n, draws = 7, 70_000
    c = Counter(r.randbelow(n) for _ in range(draws))
    chi2 = sum((c[i] - draws / n) ** 2 / (draws / n) for i in range(n))
    assert chi2 < 22.46  # chi-square 6 dof, p = 0.001


def test_errors_and_bounds():
    r = DetRNG("e")
    with pytest.raises(ValueError):
        r.randbelow(0)
    with pytest.raises(ValueError):
        r.randint(3, 2)
    with pytest.raises(IndexError):
        r.choice([])
    assert all(0.0 <= r.random() < 1.0 for _ in range(1000))
    s = r.sample(range(10), 4)
    assert len(set(s)) == 4
