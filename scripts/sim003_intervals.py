"""SIM-003: which interval method reaches nominal 95% coverage for the frontier t*? (RV-2)

Design as SIM-002 B2: one fresh hidden structure per item (RD-018), structure random
effect sigma = 0.8 on the logit scale, levels d = 1..10, target = marginal t*_0.8 of
the population-averaged curve. Methods, all on the same simulated datasets:

  percentile   bootstrap percentile interval (current default, SIM-002: ~0.92)
  basic        bootstrap basic ("reverse percentile") interval
  delta        Wald interval from the delta method on t* = (a - logit tau) / b
  profile      profile-likelihood interval: logit P = b (t - x) + logit tau,
               {t : 2 (l_max - l_prof(t)) <= 3.841}

Run:  uv run --with-editable . scripts/sim003_intervals.py [--quick]
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

from dogan.statistics.frontier import fit_logistic, profile_interval, t_star

OUT = Path(__file__).resolve().parent.parent / "research" / "experiments" / "results"
TAU, SIGMA = 0.8, 0.8
LEVELS = np.arange(1.0, 11.0)
A_TRUE, B_TRUE = 5.5 + math.log(TAU / (1 - TAU)), 1.0
LOGIT_TAU = math.log(TAU / (1 - TAU))


def expit(z: np.ndarray) -> np.ndarray:
    return 0.5 * (1.0 + np.tanh(0.5 * z))


def marginal_t() -> float:
    u = np.random.default_rng(0).normal(0, SIGMA, 200_000)
    grid = np.linspace(0, 11, 4401)
    pm = np.array([expit(A_TRUE - B_TRUE * g + u).mean() for g in grid])
    return float(grid[np.argmin(np.abs(pm - TAU))])


def simulate(rng: np.random.Generator, n_per_level: int) -> tuple[np.ndarray, np.ndarray]:
    x = np.repeat(LEVELS, n_per_level)
    u = rng.normal(0, SIGMA, x.size)  # one fresh structure per item
    y = (rng.random(x.size) < expit(A_TRUE - B_TRUE * x + u)).astype(float)
    return x, y


def loglik(a: float, b: float, x: np.ndarray, y: np.ndarray) -> float:
    z = a - b * x
    return float((y * z - np.logaddexp(0, z)).sum())


def delta_ci(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    a, b = fit_logistic(x, y)
    p = expit(a - b * x)
    w = p * (1 - p)
    X = np.column_stack([np.ones_like(x), -x])
    cov = np.linalg.inv((X * w[:, None]).T @ X)
    t = (a - LOGIT_TAU) / b
    g = np.array([1 / b, -(a - LOGIT_TAU) / b ** 2])  # gradient of t wrt (a, b)
    se = math.sqrt(float(g @ cov @ g))
    return t - 1.96 * se, t + 1.96 * se


def profile_ci(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    return profile_interval(x, y, TAU)


def main() -> None:
    quick = "--quick" in sys.argv
    reps, boots = (40, 100) if quick else (300, 400)
    target = marginal_t()
    rng = np.random.default_rng(20261130)
    out: dict[str, object] = {"target_marginal_t": round(target, 3), "sigma": SIGMA,
                              "reps": reps, "boots": boots, "designs": {}}
    for n in (20, 50, 100):
        hits = {"percentile": 0, "basic": 0, "delta": 0, "profile": 0}
        widths: dict[str, list[float]] = {k: [] for k in hits}
        estimates = []
        for _ in range(reps):
            x, y = simulate(rng, n)
            t_hat = t_star(fit_logistic(x, y), TAU)
            estimates.append(t_hat)
            draws = []
            for _ in range(boots):
                idx = rng.integers(0, x.size, x.size)
                draws.append(t_star(fit_logistic(x[idx], y[idx]), TAU))
            q_lo, q_hi = np.percentile(draws, [2.5, 97.5])
            cis = {"percentile": (q_lo, q_hi), "basic": (2 * t_hat - q_hi, 2 * t_hat - q_lo),
                   "delta": delta_ci(x, y), "profile": profile_ci(x, y)}
            for k, (lo, hi) in cis.items():
                hits[k] += lo <= target <= hi
                widths[k].append(hi - lo)
        out["designs"][f"n{n}_per_level"] = {  # type: ignore[index]
            "bias_of_point_estimate": round(float(np.mean(estimates)) - target, 4),
            "sd_of_point_estimate": round(float(np.std(estimates)), 4),
            **{k: {"coverage": round(hits[k] / reps, 3),
                   "mc_se": round(math.sqrt(0.95 * 0.05 / reps), 3),
                   "mean_width": round(float(np.mean(widths[k])), 3)} for k in hits}}
        print(n, {k: hits[k] / reps for k in hits}, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    name = "SIM-003-quick.json" if quick else "SIM-003.json"
    (OUT / name).write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
