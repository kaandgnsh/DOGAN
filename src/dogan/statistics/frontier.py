"""Capacity-frontier estimator (protocol §2, RD-003): fitted logistic, tau-crossing, bootstrap CI.

Canonical implementation. `scripts/sim001_frontier_recovery.py` keeps its own
copy unchanged so that SIM-001/002 stay byte-reproducible; a test asserts the
two agree.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from dogan.core.rng import DetRNG

FloatArr = NDArray[np.float64]


def _expit(z: FloatArr) -> FloatArr:
    return np.asarray(0.5 * (1.0 + np.tanh(0.5 * z)), dtype=np.float64)


def fit_logistic(x: FloatArr, y: FloatArr, iters: int = 50) -> FloatArr:
    """logit P = a - b*x by damped Newton with a tiny ridge (keeps separable data finite)."""
    X = np.column_stack([np.ones_like(x), -x])

    def loglik(t: FloatArr) -> float:
        z = X @ t
        return float((y * z - np.logaddexp(0, z)).sum() - 5e-4 * t @ t)

    theta = np.zeros(2)
    cur = loglik(theta)
    for _ in range(iters):
        p = _expit(X @ theta)
        g = X.T @ (y - p) - 1e-3 * theta
        H = (X * (p * (1 - p))[:, None]).T @ X + 1e-3 * np.eye(2)
        step = np.linalg.solve(H, g)
        new = cur
        for _ in range(30):  # step halving: plain Newton diverges from a flat start
            new = loglik(theta + step)
            if new >= cur:
                break
            step = step / 2
        theta, cur = theta + step, new
        if np.abs(step).max() < 1e-8:
            break
    return theta


def t_star(theta: FloatArr, tau: float) -> float:
    """Difficulty where the fitted success probability equals tau; inf if no decline."""
    a, b = float(theta[0]), float(theta[1])
    return (a - math.log(tau / (1 - tau))) / b if b > 1e-6 else math.inf


def _loglik(a: float, b: float, x: FloatArr, y: FloatArr) -> float:
    z = a - b * x
    return float((y * z - np.logaddexp(0, z)).sum())


def profile_interval(x: FloatArr, y: FloatArr, tau: float, level_chi2: float = 3.841
                     ) -> tuple[float, float]:
    """Profile-likelihood interval for t*: reparametrise logit P = b (t - x) + logit tau and,
    for each t, maximise over b. {t : 2 (l_max - l_prof(t)) <= chi2_1(0.95)}.

    SIM-003: coverage 0.947-0.960 at nominal 0.95 (percentile bootstrap: 0.927-0.930).
    """
    lt = math.log(tau / (1 - tau))
    a_hat, b_hat = (float(v) for v in fit_logistic(x, y))
    l_max = _loglik(a_hat, b_hat, x, y)
    t_hat = (a_hat - lt) / b_hat if b_hat > 1e-6 else math.inf
    if not math.isfinite(t_hat):
        return -math.inf, math.inf

    def l_prof(t: float) -> float:
        b = max(b_hat, 1e-3)
        for _ in range(30):
            p = _expit(b * (t - x) + lt)
            g = float(((y - p) * (t - x)).sum())
            h = float((p * (1 - p) * (t - x) ** 2).sum()) + 1e-9
            step = g / h
            b = max(1e-4, b + step)
            if abs(step) < 1e-8:
                break
        return _loglik(b * t + lt, b, x, y)

    def edge(direction: float) -> float:
        lo, hi = t_hat, t_hat + direction * 0.05
        while 2 * (l_max - l_prof(hi)) <= level_chi2:
            if abs(hi - t_hat) > 1e3:
                return direction * math.inf
            lo, hi = hi, hi + direction * (abs(hi - t_hat) + 0.05)
        for _ in range(40):
            mid = (lo + hi) / 2
            if 2 * (l_max - l_prof(mid)) <= level_chi2:
                lo = mid
            else:
                hi = mid
        return lo

    return edge(-1.0), edge(+1.0)


@dataclass(frozen=True)
class Frontier:
    """Estimates are censored to the tested range [x_min, x_max] (THEORY §5).

    censored = "below" means the frontier is <= x_min (floor), "above" means >= x_max
    (saturation, a lower bound only); None means inside the tested range.
    """

    tau: float
    estimate: float
    ci_low: float
    ci_high: float
    n: int
    boots: int
    censored: str | None
    note: str


def frontier(x: list[float], y: list[int], tau: float = 0.8, boots: int = 1000,
             seed: str = "frontier", method: str = "profile") -> Frontier:
    """Point estimate + 95% interval, censored to the tested range.

    method="profile" (default, RD-031): profile-likelihood interval, SIM-003 coverage
    0.947-0.960. method="bootstrap": percentile bootstrap over items, SIM-002/003
    coverage about 0.93. Items must be independent at the structure level (RD-018).
    """
    if method not in ("profile", "bootstrap"):
        raise ValueError("method must be 'profile' or 'bootstrap'")
    xa, ya = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
    if xa.shape != ya.shape or xa.size < 4:
        raise ValueError("need at least 4 paired observations")
    x_min, x_max = float(xa.min()), float(xa.max())

    def clip(v: float) -> float:  # no extrapolation outside the tested range
        return min(max(v, x_min), x_max)

    raw = t_star(fit_logistic(xa, ya), tau)
    censored = "below" if raw <= x_min else "above" if raw >= x_max else None
    if method == "profile":
        lo_p, hi_p = profile_interval(xa, ya, tau)
        return Frontier(tau, clip(raw), clip(lo_p), clip(hi_p), int(xa.size), 0, censored,
                        "95% profile-likelihood interval, censored to tested range; "
                        "simulated coverage 0.947-0.960 (SIM-003)")
    rng = DetRNG(seed)
    draws = []
    for _ in range(boots):
        idx = np.array([rng.randbelow(xa.size) for _ in range(xa.size)])
        draws.append(clip(t_star(fit_logistic(xa[idx], ya[idx]), tau)))
    lo, hi = (float(v) for v in np.percentile(draws, [2.5, 97.5]))
    return Frontier(tau, clip(raw), lo, hi, int(xa.size), boots, censored,
                    "nominal 95% percentile bootstrap, censored to tested range; "
                    "simulated coverage about 0.93 (SIM-002/003)")
