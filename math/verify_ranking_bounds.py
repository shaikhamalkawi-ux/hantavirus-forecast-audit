"""Mathematical QA only. Generated toy vectors are not empirical observations."""
import itertools
import json
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from ranking_bounds import affine_contrast, count_forecast_bounds, linear_bounds, poisson_deviance, first_tie_budget


def lp_bounds(y, c, A, B, K=0.0):
    n = len(y)
    # Variables z and absolute-deviation upper bounds t.
    ub = np.vstack([np.c_[np.eye(n), -np.eye(n)], np.c_[-np.eye(n), -np.eye(n)], np.r_[np.zeros(n), np.ones(n)][None,:]])
    rhs = np.r_[y, -y, B]
    eq = np.r_[np.ones(n), np.zeros(n)][None,:]
    results = []
    for sign in (1.0, -1.0):
        r = linprog(np.r_[sign*c, np.zeros(n)], A_ub=ub, b_ub=rhs, A_eq=eq, b_eq=[A], bounds=(0,None), method="highs")
        assert r.success, r.message
        results.append(K + sign*r.fun)
    return results


def compositions(total, n):
    if n == 1:
        yield (total,)
    else:
        for first in range(total+1):
            for rest in compositions(total-first,n-1):
                yield (first,)+rest


rng = np.random.default_rng(1132026)
max_lp = max_identity = max_integer = 0.0
checks = 0
for i in range(100):
    n = int(rng.integers(1, 13))
    y = rng.integers(0, 40, n).astype(float)
    a, b = np.exp(rng.normal(1, 2, n)), np.exp(rng.normal(1,2,n))
    A = float(rng.uniform(0, max(1,y.sum()*2)))
    d = A - y.sum()
    B = float(abs(d) + rng.uniform(0, 2*max(1,y.sum())))
    K,c = affine_contrast(a,b)
    answer = count_forecast_bounds(y,a,b,A,B)
    lo,hi = lp_bounds(y,c,A,B,K)
    max_lp = max(max_lp,abs(answer.lower-lo),abs(answer.upper-hi))
    for z in [y,answer.lower_witness,answer.upper_witness]:
        err = abs(poisson_deviance(z,a)-poisson_deviance(z,b)-(K+c@z))
        max_identity = max(max_identity,float(err))
    assert abs(answer.lower-lo) < 1e-7
    assert abs(answer.upper-hi) < 1e-7
    checks += 1

integer_checks = 0
for i in range(50):
    n = 3
    y = rng.integers(0,4,n)
    A = int(rng.integers(0,8))
    B = float(abs(A-y.sum()) + rng.integers(0,10) + .3)
    c = rng.normal(size=n)
    ans = linear_bounds(y,c,A,B,integer=True)
    feasible=[np.array(z,float) for z in compositions(A,n) if np.abs(np.array(z)-y).sum() <= B]
    vals=[c@z for z in feasible]
    err=max(abs(ans.lower-min(vals)),abs(ans.upper-max(vals)))
    max_integer=max(max_integer,float(err))
    assert err < 1e-10
    integer_checks+=1

edges=[]
for name,y,c,A,B in [
    ("zero_observations_zero_total",[0,0],[1,-2],0,0),
    ("zero_observations_positive_total",[0,0],[1,-2],7,7),
    ("positive_observations_zero_total",[2,7],[1,-2],0,9),
    ("unchanged_zero_budget",[2,7],[1,-2],9,0),
    ("all_coefficients_equal",[0,3,8],[5,5,5],7,12),
    ("deletion_only_boundary",[0,3,8],[-2,4,1],7,4),
    ("addition_only_boundary",[0,3,8],[-2,4,1],14,3),
    ("full_simplex",[0,3,8],[-2,4,1],14,25),
]:
    y,c=np.array(y,float),np.array(c,float)
    ans=linear_bounds(y,c,A,B)
    lo,hi=lp_bounds(y,c,A,B)
    assert np.allclose([ans.lower,ans.upper],[lo,hi],atol=1e-9)
    if B >= A+y.sum():
        assert np.allclose([ans.lower,ans.upper],[A*c.min(),A*c.max()])
    edges.append(name)

try:
    linear_bounds([2,7],[1,-2],7,1)
except ValueError:
    edges.append("infeasible_budget_rejected")
else:
    raise AssertionError("Infeasible set accepted")
try:
    affine_contrast([0,1],[1,1])
except ValueError:
    edges.append("zero_forecast_rejected")
else:
    raise AssertionError("Zero forecast silently clipped")

threshold_checks=0
max_threshold=0.0
for i in range(25):
    n=5
    y=rng.integers(0,20,n).astype(float)
    c=rng.normal(size=n)
    A=float(rng.uniform(0,max(1,2*y.sum())))
    K=float(rng.normal()*20)
    for favored in ["a","b"]:
        actual=first_tie_budget(y,c,A,intercept=K,favored=favored)
        sign=1 if favored=="a" else -1
        ub=np.vstack([np.c_[np.eye(n),-np.eye(n)],np.c_[-np.eye(n),-np.eye(n)],np.r_[-sign*c,np.zeros(n)][None,:]])
        rhs=np.r_[y,-y,sign*K]
        eq=np.r_[np.ones(n),np.zeros(n)][None,:]
        lp=linprog(np.r_[np.zeros(n),np.ones(n)],A_ub=ub,b_ub=rhs,A_eq=eq,b_eq=[A],bounds=(0,None),method="highs")
        if lp.success:
            err=abs(lp.fun-actual)
            max_threshold=max(max_threshold,err)
            assert err < 1e-7
        else:
            assert lp.status==2 and np.isinf(actual)
        threshold_checks+=1

out={"purpose":"Mathematical QA on generated toy inputs; not scientific data or empirical validation", "random_seed":1132026,"lp_comparisons":checks,"integer_exhaustive_comparisons":integer_checks,"first_tie_budget_lp_comparisons":threshold_checks,"edge_cases":edges,"maximum_absolute_lp_difference":max_lp,"maximum_absolute_affine_identity_residual":max_identity,"maximum_absolute_integer_bruteforce_difference":max_integer,"maximum_absolute_first_tie_budget_lp_difference":max_threshold,"status":"PASS"}
Path(__file__).with_name("ranking_bounds_verification.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out,indent=2))
