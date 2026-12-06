"""Leave-cell-out predictive comparison with an ISA reliability null."""

from __future__ import annotations

import argparse
import csv
import json
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.special import expit

from dogan.core.rng import DetRNG

RESULTS = Path(__file__).resolve().parents[1] / "research" / "experiments" / "results"
OPTIMA = (2, 3, 4, 5)
BUDGETS = (12, 24, 48)
BASELINES = ("aggregate", "reliability")


def loss(y, p):
    p = np.clip(p, 1e-12, 1.0 - 1e-12)
    return -np.where(y, np.log(p), np.log1p(-p))


def features(o, b):
    return np.column_stack([np.ones(len(o)), o, np.log2(b / 12)])


def fit(train):
    o, b, y = train.T
    aggregate = float(y.mean())
    reliability = minimize_scalar(lambda q: loss(y, q ** (2 * o)).sum(),
                                  bounds=(0.001, 0.999999), method="bounded")
    x = features(o, b)

    def logistic(theta):
        z = x @ theta
        nll = np.logaddexp(0, z).sum() - y @ z
        return float(nll), x.T @ (expit(z) - y)

    fitted = minimize(logistic, np.zeros(3), jac=True, method="L-BFGS-B",
                      bounds=((None, None), (None, 0), (0, None)))
    if not reliability.success or not fitted.success:
        raise ValueError("calibration optimisation failed")
    return aggregate, float(reliability.x), fitted.x


def fit_cells(y_by_cell: dict[tuple[int, int, int], int]) -> tuple[list[dict], dict]:
    predictions = []
    models = {}
    for o, b in product(OPTIMA, BUDGETS):
        train = np.array([(ot, bt, y) for (ot, bt, i), y in y_by_cell.items()
                          if i < 30 and (ot, bt) != (o, b)])
        aggregate, reliability, fitted = fit(train)
        models[f"O{o}|B{b}"] = {"n_calibration": len(train), "aggregate": aggregate,
                                "step_reliability": reliability, "logistic": fitted.tolist()}
        for i in range(30, 40):
            predictions.append({"O": o, "budget": b, "item": i, "y": y_by_cell[o, b, i],
                                "aggregate": aggregate, "reliability": reliability ** (2 * o),
                                "logistic": float(expit(features(np.array([o]), np.array([b])) @ fitted)[0])})
    return predictions, models


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=RESULTS)
    args = parser.parse_args()
    with (RESULTS / "EXP-013b.csv").open(newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r["agent"].startswith("infer_")]
    outcomes = {(int(r["O"]), int(r["budget"]), int(r["item"])): int(r["outcome"] == "success")
                for r in rows}
    if len(rows) != len(outcomes) or set(outcomes) != set(product(OPTIMA, BUDGETS, range(40))):
        raise ValueError("expected exactly one reference result per (O, B, item)")
    predictions, models = fit_cells(outcomes)

    y = np.array([row["y"] for row in predictions])
    losses = {name: loss(y, np.array([row[name] for row in predictions]))
              for name in (*BASELINES, "logistic")}
    positions = {(row["O"], row["budget"], row["item"]): j for j, row in enumerate(predictions)}
    rng = DetRNG("exp024/stratified-paired-bootstrap")
    draws = np.array([[positions[o, b, i] for o in OPTIMA
                       for i in [30 + rng.randbelow(10) for _ in range(10)] for b in BUDGETS]
                      for _ in range(2000)])
    improvements = {}
    for baseline in BASELINES:
        delta = losses[baseline] - losses["logistic"]
        interval = np.percentile(delta[draws].mean(axis=1), [2.5, 97.5]).tolist()
        improvements[baseline] = {"mean": float(delta.mean()), "ci95_paired": interval,
                                  "positive_interval": interval[0] > 0}
    summary = {"n_held_out_episodes": len(predictions), "n_held_out_items": 40,
               "mean_log_loss": {name: float(values.mean()) for name, values in losses.items()},
               "improvement_over_baseline": improvements, "calibration_fits": models}

    args.out_dir.mkdir(parents=True, exist_ok=True)
    with (args.out_dir / "EXP-024.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(predictions[0]))
        writer.writeheader()
        writer.writerows(predictions)
    (args.out_dir / "EXP-024.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
