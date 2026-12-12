"""Exact sensitivity bounds for fixed positive count-mean forecasts.

This implements a mathematical sensitivity scenario, NOT reconstruction of true
monthly counts or a model of surveillance revisions. The ambiguity set is
    z >= 0, sum(z) = annual_total, ||z-observed||_1 <= l1_budget.
`integer=True` restricts z to integer counts. Source compatibility and the choice
of annual total/budget must be justified outside this module.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np


@dataclass
class Bounds:
    lower: float
    upper: float
    lower_witness: np.ndarray
    upper_witness: np.ndarray
    feasible_minimum_budget: float
    requested_budget: float
    integer: bool


def poisson_deviance(y, mu):
    y = np.asarray(y, dtype=float)
    mu = np.asarray(mu, dtype=float)
    if y.shape != mu.shape or np.any(y < 0) or np.any(mu <= 0):
        raise ValueError("Nonnegative observations and strictly positive equal-shape means required")
    out = mu - y
    pos = y > 0
    out[pos] += y[pos] * np.log(y[pos] / mu[pos])
    return 2.0 * float(out.sum())


def affine_contrast(a, b):
    """Return K,c for D(z,a)-D(z,b)=K+c@z."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.ndim != 1 or a.shape != b.shape or a.size == 0:
        raise ValueError("Nonempty equal-shape vectors required")
    if not (np.isfinite(a).all() and np.isfinite(b).all()):
        raise ValueError("Finite means required")
    if np.any(a <= 0) or np.any(b <= 0):
        raise ValueError("Strictly positive means required; do not silently clip zeros")
    # Difference of logs avoids overflow of b/a.
    return float(2 * (a.sum() - b.sum())), 2 * (np.log(b) - np.log(a))


def linear_bounds(observed, coefficient, annual_total, l1_budget, *, intercept=0.0, integer=False):
    y = np.asarray(observed, float)
    c = np.asarray(coefficient, float)
    if y.ndim != 1 or y.size == 0 or y.shape != c.shape:
        raise ValueError("Nonempty equal-shape vectors required")
    if not (np.isfinite(y).all() and np.isfinite(c).all()) or np.any(y < 0):
        raise ValueError("Finite coefficients and finite nonnegative observations required")
    A, B, K = float(annual_total), float(l1_budget), float(intercept)
    if not all(math.isfinite(t) for t in (A, B, K)) or A < 0 or B < 0:
        raise ValueError("Finite nonnegative total/budget and finite intercept required")
    if integer and (np.any(y != np.round(y)) or A != round(A)):
        raise ValueError("Integer mode requires integer observations and annual total")
    Y = float(y.sum())
    d = A - Y
    tol = 1e-10 * max(1.0, A, Y, B)
    if B < abs(d) - tol:
        raise ValueError("Infeasible ambiguity set: budget below absolute annual discrepancy")
    # Only tolerance-scale roundoff may be projected to the feasible boundary.
    B = max(B, abs(d))
    removal = min(Y, (B - d) / 2.0)
    if integer:
        removal = min(Y, math.floor((B - d) / 2.0 + 1e-12))
    addition = removal + d
    if addition < -tol:
        raise AssertionError("Internal infeasible addition")
    addition = max(0.0, addition)

    def witness(maximize):
        z = y.copy()
        order = np.argsort(c, kind="stable")
        if not maximize:
            order = order[::-1]
        remain = removal
        for i in order:
            take = min(float(z[i]), remain)
            z[i] -= take
            remain -= take
            if remain <= tol:
                break
        target = int(np.argmax(c) if maximize else np.argmin(c))
        z[target] += addition
        if abs(float(z.sum()) - A) > 10 * tol or np.any(z < -tol):
            raise AssertionError("Witness violates mass constraint")
        if float(np.abs(z - y).sum()) > B + 10 * tol:
            raise AssertionError("Witness violates movement budget")
        return z

    zmin, zmax = witness(False), witness(True)
    return Bounds(K + float(c @ zmin), K + float(c @ zmax), zmin, zmax, abs(d), B, bool(integer))


def count_forecast_bounds(observed, a, b, annual_total, l1_budget, *, integer=False):
    K, c = affine_contrast(a, b)
    return linear_bounds(observed, c, annual_total, l1_budget, intercept=K, integer=integer)


def contrast_budget_breakpoints(observed, coefficient, annual_total):
    """Candidate breakpoints in continuous bounds, including feasible endpoints.

    Tied coefficients or zero counts can produce redundant breakpoints. The
    entire simplex is certainly contained by B=A+sum(y); extrema may saturate
    earlier. Actual ranking-reversal thresholds can be solved from piecewise
    linear interpolation or independent LP.
    """
    y, c = np.asarray(observed, float), np.asarray(coefficient, float)
    if y.ndim != 1 or y.shape != c.shape or np.any(y < 0) or y.size == 0:
        raise ValueError("Invalid vectors")
    A = float(annual_total)
    if A < 0 or not np.isfinite(A) or not np.isfinite(y).all() or not np.isfinite(c).all():
        raise ValueError("Finite nonnegative inputs required")
    Y = float(y.sum())
    d = A - Y
    lo, hi = abs(d), A + Y
    knots = [lo, hi]
    for order in (np.argsort(c, kind="stable"), np.argsort(-c, kind="stable")):
        knots.extend(float(v) for v in (d + 2 * np.cumsum(y[order])) if lo <= v <= hi)
    return sorted(set(knots))


def first_tie_budget(observed, coefficient, annual_total, *, intercept=0.0, favored="a"):
    """Smallest continuous L1 budget at which a strict ranking is uncertified.

    The contrast is loss(a)-loss(b). `favored='a'` finds the first upper bound
    reaching zero; `favored='b'` finds the first lower bound reaching zero.
    Returns infinity if that event is impossible even on the full simplex.
    This is a deterministic sensitivity threshold, not a confidence level.
    """
    if favored not in ("a", "b"):
        raise ValueError("favored must be 'a' or 'b'")
    knots = contrast_budget_breakpoints(observed, coefficient, annual_total)
    def value(budget):
        b = linear_bounds(observed, coefficient, annual_total, budget, intercept=intercept)
        return b.upper if favored == "a" else -b.lower
    last_b, last_v = knots[0], value(knots[0])
    if last_v >= 0:
        return last_b
    for B in knots[1:]:
        v = value(B)
        if v >= 0:
            if v == last_v:
                return last_b
            return last_b + (B-last_b)*(-last_v)/(v-last_v)
        last_b,last_v=B,v
    return float("inf")
