"""Data-free R2 count deviance decomposition and past-only nested selection."""
import numpy as np
import pandas as pd
from scipy.special import rel_entr
from scipy.optimize import minimize
from r2_glm_frozen import trend_calendar_glm
MEMORIES = ('last', 'last3', 'all')

def components(y, mu):
    y, mu = np.asarray(y, float), np.asarray(mu, float)
    assert y.shape == mu.shape and (y >= 0).all() and (mu >= 0).all()
    assert np.isfinite(y).all() and np.isfinite(mu).all()
    Y, M = y.sum(), mu.sum()
    D = float(2 * np.sum(rel_entr(y, mu) - y + mu))
    A = float(2 * (rel_entr(Y, M) - Y + M))
    # No zero-total training block occurs in these sources. Boundary explicitly handled.
    if Y == 0:
        T = 0.0
    elif M == 0:
        T = float('nan')  # q is not defined; no artificial allocation is asserted
    else:
        T = float(2 * Y * np.sum(rel_entr(y / Y, mu / M)))
    if np.isfinite(D) and np.isfinite(T):
        assert abs(D - A - T) < 1e-7
        assert min(D, A, T) > -1e-7
    return {'deviance': D, 'annual_deviance': A, 'allocation_deviance': T,
            'deviance_per_case': D / Y if Y else float('nan'),
            'annual_per_case': A / Y if Y else float('nan'),
            'allocation_per_case': T / Y if Y else float('nan'),
            'mae': float(np.mean(np.abs(y - mu))), 'rmse': float(np.sqrt(np.mean((y - mu) ** 2))),
            'observed_total': float(Y), 'predicted_total': float(M),
            'zero_mean_cells': int((mu == 0).sum())}


def history(h, method):
    return h[-1:] if method == 'last' else h[-3:] if method == 'last3' else h

def annual_blocks(frame, calendar):
    first_month = 1 if calendar == 'Jan-Dec' else 7
    records = []
    for start in frame.date[frame.date.dt.month == first_month]:
        target_dates = pd.date_range(start, periods=12, freq='MS')
        subset = frame[frame.date.isin(target_dates)].sort_values('date')
        if len(subset) == 12 and np.array_equal(subset.date, target_dates):
            records.append({'start': start, 'end': target_dates[-1], 'year': target_dates[-1].year,
                            'dates': target_dates, 'y': subset.cases.to_numpy(float)})
    return records

def means(h,alpha=.5):
    M={k:history(h,k).sum(axis=1).mean() for k in MEMORIES}
    q={}
    for k in MEMORIES:
        c=history(h,k).sum(axis=0)+alpha
        q[k]=c/c.sum()
    return M,q


def select(h,delay):
    loss_a={k:0. for k in MEMORIES}; loss_q={k:0. for k in MEMORIES}
    records=[]
    for j in range(5+delay,len(h)):
        fit=h[:j-delay]
        assert len(fit)>=5 and j<len(h)
        M,q=means(fit)
        for k in MEMORIES:
            s=components(h[j],M[k]*q[k])
            loss_a[k]+=s['annual_deviance'];loss_q[k]+=s['allocation_deviance']
            records.append({'inner_target_index':j,'inner_training_years':len(fit),'memory':k,
                            'annual_deviance':s['annual_deviance'],'allocation_deviance':s['allocation_deviance']})
    assert records, 'No eligible inner validation origins'
    a=min(MEMORIES,key=lambda k:loss_a[k]); q=min(MEMORIES,key=lambda k:loss_q[k])
    coupled=min(MEMORIES,key=lambda k:loss_a[k]+loss_q[k])
    return a,q,coupled,records

def math_tests():
    rng = np.random.default_rng(11302)
    residual, contrast_residual = 0.0, 0.0
    for _ in range(1000):
        y = rng.integers(0, 1000, 12).astype(float)
        M, N = rng.uniform(0.1, 20000, 2)
        q, r = rng.dirichlet(np.ones(12), 2)
        s = components(y, M*q)
        residual = max(residual, abs(s['deviance']-s['annual_deviance']-s['allocation_deviance']))
        lhs = components(y,M*q)['deviance']-components(y,N*q)['deviance']
        rhs = components(y,M*r)['deviance']-components(y,N*r)['deviance']
        contrast_residual = max(contrast_residual, abs(lhs-rhs))
    assert residual < 1e-7 and contrast_residual < 1e-7
    assert components(np.zeros(12), np.ones(12))['deviance'] == 24
    assert components(np.zeros(12), np.zeros(12))['deviance'] == 0
    assert np.isinf(components(np.ones(12), np.zeros(12))['deviance'])
    assert components(np.arange(12),np.arange(12))['deviance'] == 0
    assert np.isinf(components(np.arange(1,13),np.arange(12))['deviance'])
    # Independent generic convex optimizer checks the profiled GLM on fixed QA data.
    h = rng.integers(5, 500, (10,12)).astype(float)
    pred, diagnostic = trend_calendar_glm(h, 10)
    t = np.repeat(np.arange(10),12)
    X = np.column_stack([np.tile(np.eye(12),(10,1)),t])
    def obj(b):
        eta = X@b; return float(np.sum(np.exp(eta)-h.ravel()*eta))
    def jac(b):
        return X.T@(np.exp(X@b)-h.ravel())
    initial = np.r_[np.log(h.mean(axis=0)),0.0]
    fit = minimize(obj,initial,jac=jac,method='BFGS',options={'gtol':1e-7,'maxiter':500})
    pred2 = np.exp(fit.x[:12]+fit.x[12]*10)
    max_relative = float(np.max(np.abs(pred-pred2)/pred))
    assert max_relative < 1e-5
    return {'random_mathematical_test_data_only_are_synthetic': True, 'random_trials':1000, 'edge_cases':5,
            'max_factorization_error':residual, 'max_cross_contrast_error':contrast_residual,
            'profiled_GLM_vs_generic_optimizer_max_relative_prediction_error':max_relative,
            'generic_optimizer_success':bool(fit.success), 'generic_optimizer_message':str(fit.message)}

if __name__ == "__main__":
    print(math_tests())
