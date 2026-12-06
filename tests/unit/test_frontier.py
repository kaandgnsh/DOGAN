import math

import numpy as np
import pytest

from dogan.statistics.frontier import fit_logistic, frontier, t_star


def _data(a=6.886, b=1.0, n=400, seed=0):
    rng = np.random.default_rng(seed)
    x = np.repeat(np.arange(1.0, 11.0), n)
    y = (rng.random(x.size) < 1 / (1 + np.exp(-(a - b * x)))).astype(float)
    return x, y


def test_recovers_known_frontier():
    x, y = _data()
    assert t_star(fit_logistic(x, y), 0.8) == pytest.approx(5.5, abs=0.1)


def test_matches_frozen_sim_copy():
    import importlib.util
    from pathlib import Path
    path = Path(__file__).resolve().parents[2] / "scripts" / "sim001_frontier_recovery.py"
    pytest.importorskip("scipy")
    spec = importlib.util.spec_from_file_location("sim001", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    x, y = _data(n=50, seed=3)
    assert np.allclose(mod.fit_logistic(x, y), fit_logistic(x, y), atol=1e-8)


def test_frontier_ci_contains_truth_and_flat_data_is_inf():
    x, y = _data(n=60, seed=1)
    f = frontier(list(x), list(y.astype(int)), boots=200)
    assert f.ci_low <= 5.5 <= f.ci_high and f.ci_low <= f.estimate <= f.ci_high
    assert f.censored is None
    sat = frontier([1.0, 2.0, 3.0] * 10, [1] * 30, boots=50)  # never fails: saturation
    assert sat.censored == "above" and sat.estimate == 3.0 == sat.ci_high
    floor = frontier([1.0, 2.0, 3.0] * 10, [0] * 30, boots=50)
    assert floor.censored == "below" and floor.estimate == 1.0
    assert math.isinf(t_star(np.array([1.0, 0.0]), 0.8))
    with pytest.raises(ValueError):
        frontier([1.0], [1])
