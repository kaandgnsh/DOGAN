# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "scipy"]
# ///
"""SIM-001: does the frontier estimator recover a known capacity frontier?

Simulated agents with a known success curve are "tested" at several sample
sizes. Three questions (see research/experiments/SIM-001.md):

  A. Bias of the directive's LCB-threshold rule vs the fitted-curve estimator
     (RD-003), as a function of items per difficulty level.
  B. Coverage of 95% intervals for t*_0.8 when items are clustered by hidden
     structure: naive (iid) bootstrap vs structure-level (cluster) bootstrap.
  C. Can held-out log-loss tell a "reliability-only" agent (amalgamation
     null, P = (1-eps)^n_steps) from a "structural" agent whose success
     depends on compositional depth? (RD-014)

Run:  uv run scripts/sim001_frontier_recovery.py [--quick]
Deterministic for a given seed. Prints a JSON summary.
"""

from __future__ import annotations

import json
import sys

import numpy as np
from scipy.special import expit, logit
from scipy.stats import beta as beta_dist

TAU = 0.8
LEVELS = np.arange(1, 11, dtype=float)          # difficulty levels d = 1..10
TRUE_A, TRUE_B = 5.5 + logit(TAU), 1.0           # true curve: logit P = a - b d  ->  t* = 5.5
TRUE_T = (TRUE_A - logit(TAU)) / TRUE_B
SIGMA_STRUCT = 0.8                               # sd of hidden-structure random effect (logit scale)


# Frozen copy for SIM-001/002 reproducibility; canonical version: dogan.statistics.frontier.
def fit_logistic(x: np.ndarray, y: np.ndarray, w: np.ndarray | None = None, iters: int = 50) -> np.ndarray:
    """2-parameter logistic regression by Newton-Raphson with a tiny ridge (handles separation)."""
    X = np.column_stack([np.ones_like(x), -x])
    w = np.ones_like(y) if w is None else w
    def loglik(t: np.ndarray) -> float:
        z = X @ t
        return float((w * (y * z - np.logaddexp(0, z))).sum() - 5e-4 * t @ t)

    theta = np.array([0.0, 0.0])
    cur = loglik(theta)
    for _ in range(iters):
        p = expit(X @ theta)
        g = X.T @ (w * (y - p)) - 1e-3 * theta
        H = (X * (w * p * (1 - p))[:, None]).T @ X + 1e-3 * np.eye(2)
        step = np.linalg.solve(H, g)
        for _ in range(30):  # step halving: plain Newton diverges from a flat start
            new = loglik(theta + step)
            if new >= cur:
                break
            step /= 2
        theta, cur = theta + step, new
        if np.abs(step).max() < 1e-8:
            break
    return theta


def t_star(theta: np.ndarray) -> float:
    a, b = theta
    return float((a - logit(TAU)) / b) if b > 1e-6 else float("inf")


def lcb_rule(levels: np.ndarray, k: np.ndarray, n: np.ndarray) -> float:
    """Directive §11 rule: highest level whose one-sided 95% Clopper-Pearson LCB >= tau (0 if none)."""
    lcb = np.where(k > 0, beta_dist.ppf(0.05, np.maximum(k, 1), n - k + 1), 0.0)
    ok = levels[lcb >= TAU]
    return float(ok.max()) if ok.size else 0.0


def simulate(rng: np.random.Generator, n_per_level: int, structs_per_level: int, sigma: float):
    """Return per-item (d, y, struct_id) for one simulated evaluation run."""
    per_struct = max(1, n_per_level // structs_per_level)
    d, y, sid = [], [], []
    s = 0
    for lv in LEVELS:
        u = rng.normal(0, sigma, structs_per_level)
        for j in range(structs_per_level):
            p = expit(TRUE_A - TRUE_B * lv + u[j])
            y.extend(rng.random(per_struct) < p)
            d.extend([lv] * per_struct)
            sid.extend([s] * per_struct)
            s += 1
    return np.array(d), np.array(y, float), np.array(sid)


def part_a(rng, reps: int) -> dict:
    out = {}
    for n in (10, 20, 30, 50, 100):
        lcb_t, fit_t = [], []
        for _ in range(reps):
            d, y, _ = simulate(rng, n, n, 0.0)  # iid items: isolates the sample-size effect
            k = np.array([y[d == lv].sum() for lv in LEVELS])
            lcb_t.append(lcb_rule(LEVELS, k, np.full_like(k, n)))
            fit_t.append(t_star(fit_logistic(d, y)))
        out[n] = {"lcb_rule_mean": round(float(np.mean(lcb_t)), 3),
                  "fitted_mean": round(float(np.mean(fit_t)), 3),
                  "fitted_rmse": round(float(np.sqrt(np.mean((np.array(fit_t) - TRUE_T) ** 2))), 3)}
    # true integer frontier under the rule's own definition (highest level with P >= tau)
    p_true = expit(TRUE_A - TRUE_B * LEVELS)
    return {"true_t_star": TRUE_T, "true_integer_level": float(LEVELS[p_true >= TAU].max()), "by_n": out}


def part_b(rng, reps: int, boots: int, designs=((20, 4), (50, 5), (100, 10))) -> dict:
    out = {}
    for n, m in designs:
        cover_iid = cover_clu = 0
        width_iid, width_clu = [], []
        for _ in range(reps):
            d, y, sid = simulate(rng, n, m, SIGMA_STRUCT)
            bi, bc = [], []
            idx = np.arange(d.size)
            structs = np.unique(sid)
            lvl_of = {s: d[sid == s][0] for s in structs}
            by_level = {lv: [s for s in structs if lvl_of[s] == lv] for lv in LEVELS}
            members = {s: idx[sid == s] for s in structs}
            for _ in range(boots):
                r = rng.choice(idx, idx.size)                       # naive iid bootstrap
                bi.append(t_star(fit_logistic(d[r], y[r])))
                pick = np.concatenate([members[s] for lv in LEVELS     # resample structures within level
                                       for s in rng.choice(by_level[lv], len(by_level[lv]))])
                bc.append(t_star(fit_logistic(d[pick], y[pick])))
            for arr, tag in ((bi, "iid"), (bc, "clu")):
                lo, hi = np.percentile(arr, [2.5, 97.5])
                if tag == "iid":
                    cover_iid += lo <= TRUE_T_MARG <= hi
                    width_iid.append(hi - lo)
                else:
                    cover_clu += lo <= TRUE_T_MARG <= hi
                    width_clu.append(hi - lo)
        out[f"n{n}_structs{m}"] = {"coverage_iid": round(cover_iid / reps, 3),
                                   "coverage_cluster": round(cover_clu / reps, 3),
                                   "width_iid": round(float(np.mean(width_iid)), 3),
                                   "width_cluster": round(float(np.mean(width_clu)), 3)}
    return {"target": "marginal t*_0.8 under structure random effect", "target_value": round(TRUE_T_MARG, 3),
            "sigma_struct": SIGMA_STRUCT, "by_design": out}


def marginal_t_star(sigma: float) -> float:
    """t* of the population-averaged curve E_u[expit(a - b d + u)] (what a pooled fit estimates)."""
    u = np.random.default_rng(0).normal(0, sigma, 200_000)
    grid = np.linspace(0, 11, 2201)
    pm = np.array([expit(TRUE_A - TRUE_B * g + u).mean() for g in grid])
    return float(grid[np.argmin(np.abs(pm - TAU))])


def part_c(rng, reps: int, n_items: int = 400, coupling: float = 2.5) -> dict:
    """Items have steps n in 2..20 and depth k in 1..6 (correlated). Two agent types; fit both models."""
    correct = {"reliability_agent": 0, "structural_agent": 0}
    for agent in correct:
        for _ in range(reps):
            depth = rng.integers(1, 7, n_items).astype(float)
            steps = (np.clip(np.round(2 + coupling * depth + rng.normal(0, 2.5, n_items)), 2, 20) if coupling
                     else rng.integers(2, 21, n_items).astype(float))  # coupling=0: generator sets steps independently
            if agent == "reliability_agent":
                p = (1 - 0.03) ** steps
            else:
                p = expit(4.0 - 1.1 * depth)
            y = (rng.random(n_items) < p).astype(float)
            tr, te = slice(0, n_items // 2), slice(n_items // 2, None)
            # null: log P = n * log(1-eps) -> 1-parameter MLE in closed form via grid
            eps_grid = np.linspace(1e-4, 0.5, 2000)
            ll = [(y[tr] * steps[tr] * np.log1p(-e) + (1 - y[tr]) * np.log1p(-(1 - e) ** steps[tr] + 1e-12)).sum()
                  for e in eps_grid]
            e_hat = eps_grid[int(np.argmax(ll))]
            p_null = np.clip((1 - e_hat) ** steps[te], 1e-6, 1 - 1e-6)
            th = fit_logistic(depth[tr], y[tr])
            p_str = np.clip(expit(th[0] - th[1] * depth[te]), 1e-6, 1 - 1e-6)
            nll = lambda q: -np.mean(y[te] * np.log(q) + (1 - y[te]) * np.log(1 - q))
            better_struct = nll(p_str) < nll(p_null)
            correct[agent] += better_struct if agent == "structural_agent" else not better_struct
    return {k: round(v / reps, 3) for k, v in correct.items()} | {"n_items": n_items, "coupling": coupling, "split": "50/50 train/test"}


TRUE_T_MARG = marginal_t_star(SIGMA_STRUCT)

# self-checks: estimator recovers the truth on noiseless large data; LCB rule matches its definition
_d = np.repeat(LEVELS, 4000)
_y = (np.random.default_rng(1).random(_d.size) < expit(TRUE_A - TRUE_B * _d)).astype(float)
assert abs(t_star(fit_logistic(_d, _y)) - TRUE_T) < 0.1
assert lcb_rule(np.array([1.0, 2.0]), np.array([14, 0]), np.array([14, 14])) == 1.0

if __name__ == "__main__":
    quick = "--quick" in sys.argv
    if "--sim002" in sys.argv:
        # SIM-002: fixes suggested by SIM-001 failures (one fresh structure per item; decoupled features)
        rng = np.random.default_rng(20261129)
        r = 20 if quick else 200
        result = {
            "B2_fresh_structures": part_b(rng, r, 60 if quick else 300,
                                          designs=((20, 20), (50, 50), (100, 100), (100, 25))),
            "C2_decoupled_400": part_c(rng, r, 400, coupling=0.0),
            "C2_coupled_800": part_c(rng, r, 800, coupling=2.5),
            "C2_decoupled_800": part_c(rng, r, 800, coupling=0.0),
        }
        print(json.dumps(result, indent=1))
        sys.exit(0)
    rng = np.random.default_rng(20261128)
    result = {
        "A_bias_vs_n": part_a(rng, 60 if quick else 400),
        "B_cluster_coverage": part_b(rng, 30 if quick else 200, 60 if quick else 300),
        "C_amalgamation_identification": part_c(rng, 30 if quick else 200),
    }
    print(json.dumps(result, indent=1))
