from hypothesis import given
from hypothesis import strategies as st

from dogan.core.rng import DetRNG


@given(st.binary(max_size=64), st.integers(min_value=1, max_value=10**12))
def test_randbelow_in_range(seed, n):
    r = DetRNG(seed)
    assert all(0 <= r.randbelow(n) < n for _ in range(20))


@given(st.text(max_size=20), st.lists(st.integers(), max_size=30))
def test_shuffle_is_permutation_and_deterministic(seed, xs):
    a, b = list(xs), list(xs)
    DetRNG(seed).shuffle(a)
    DetRNG(seed).shuffle(b)
    assert a == b and sorted(a) == sorted(xs)
