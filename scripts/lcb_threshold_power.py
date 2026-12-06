# /// script
# requires-python = ">=3.12"
# dependencies = ["scipy"]
# ///
"""EXP-000: how the directive's LCB-threshold capacity rule depends on sample size.

Rule under test: a difficulty level counts as "within capacity" if the
one-sided 95% Clopper-Pearson lower bound of the success rate is >= tau.

Run:  uv run scripts/lcb_threshold_power.py
"""

from scipy.stats import beta, binom

ALPHA, TAU = 0.05, 0.8
NS = (14, 20, 30, 50, 100)
TRUE_P = (0.85, 0.9, 0.95)


def lcb(k: int, n: int, alpha: float = ALPHA) -> float:
    return 0.0 if k == 0 else float(beta.ppf(alpha, k, n - k + 1))


def min_successes(n: int, tau: float = TAU) -> int | None:
    return next((k for k in range(n + 1) if lcb(k, n) >= tau), None)


def p_certify(true_p: float, n: int, tau: float = TAU) -> float:
    k = min_successes(n, tau)
    return 0.0 if k is None else float(binom.sf(k - 1, n, true_p))


# self-check: with all successes the bound is alpha**(1/n): n=14 passes 0.8, n=13 does not
assert abs(lcb(14, 14) - ALPHA ** (1 / 14)) < 1e-9 and lcb(14, 14) >= TAU > lcb(13, 13)

if __name__ == "__main__":
    print("n, min successes to certify tau=0.8")
    for n in NS:
        print(n, min_successes(n))
    print("P(certify 0.8 | true p), by n")
    for p in TRUE_P:
        print(p, [round(p_certify(p, n), 3) for n in NS])
