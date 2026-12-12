import numpy as np
from scipy.special import logsumexp
from scipy.optimize import brentq
def trend_calendar_glm(h, target_index):
    """Exact profile MLE for log(mu_jm)=alpha_m+beta*j on full annual blocks.

    Profile shape is pooled counts. It is a standard Poisson GLM fit, not a new
    forecasting method. Positive monthly pooled counts and interior trend score
    are checked; zero support is an explicit fitting failure, not silently fixed.
    """
    n, k = h.shape
    t = np.arange(n, dtype=float)
    yearly, monthly, S = h.sum(axis=1), h.sum(axis=0), h.sum()
    if n < 2 or S <= 0 or (monthly <= 0).any():
        raise ValueError('GLM full-rank positive monthly support required')
    observed_mean_t = float(np.dot(t, yearly) / S)
    if not 0 < observed_mean_t < n - 1:
        raise ValueError('GLM finite trend MLE does not exist')
    def moment(b):
        weights = np.exp(b*t - logsumexp(b*t))
        return float(np.dot(t, weights) - observed_mean_t)
    beta = brentq(moment, -64.0, 64.0, xtol=1e-14, rtol=1e-14)
    log_z = logsumexp(beta*t)
    fitted = np.exp(np.log(monthly)[None, :] + beta*t[:, None] - log_z)
    prediction = np.exp(np.log(monthly) + beta*target_index - log_z)
    gradient = max(np.max(np.abs((fitted-h).sum(axis=0))), abs(np.sum((fitted-h)*t[:, None])))
    assert gradient < 1e-6
    residual = ((h-fitted)/np.sqrt(fitted)).ravel()
    df = h.size - (k+1)
    diagnostic = {'beta_per_year': float(beta), 'maximum_score_gradient': float(gradient),
                  'pearson_dispersion_in_sample': float(np.sum(residual**2)/df),
                  'pearson_residual_lag1_in_sample': float(np.corrcoef(residual[:-1], residual[1:])[0, 1]),
                  'n_fit_months': int(h.size), 'n_parameters': k+1,
                  'interpretation': 'mean-fit diagnostics only; no independent Poisson inference'}
    return prediction, diagnostic
