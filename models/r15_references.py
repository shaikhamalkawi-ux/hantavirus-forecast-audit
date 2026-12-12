"""Data-free extract of R15 fixed references and NB2 comparator."""
import warnings
import numpy as np
from scipy.special import xlogy
import statsmodels.api as sm

def dev(y,x):
 y,x=np.asarray(y,float),np.asarray(x,float); assert np.isfinite(x).all() and (x>0).all() and (y>=0).all(); return float(2*np.sum(xlogy(y,y)-xlogy(y,x)-y+x))
def metrics(y,x):
 d=dev(y,x); a=dev([sum(y)],[sum(x)]); return dict(D=d,annual_D=a,allocation_D=d-a,MAE=float(abs(y-x).mean()),annual_abs_error=float(abs(sum(y)-sum(x))),annual_forecast=float(sum(x)),observed_total=int(sum(y)))
def design(dates,start):
 t=(dates.year-start.year)*12+dates.month-start.month
 return np.column_stack([np.ones(len(dates)),np.asarray(t)/12]+[np.asarray(dates.month==i,float) for i in range(2,13)])
def nb_fit(hist,dates):
 X=design(hist.index,hist.index[0]); Xt=design(dates,hist.index[0]); y=hist.to_numpy(float); info={'alpha':None,'converged':False,'rank':int(np.linalg.matrix_rank(X)),'warning_count':0,'failure':''}
 try:
  assert info['rank']==X.shape[1]
  with warnings.catch_warnings(record=True) as ws:
   warnings.simplefilter('always'); poisson=sm.GLM(y,X,family=sm.families.Poisson()).fit(maxiter=200,tol=1e-10); assert poisson.converged
   mu=poisson.fittedvalues; alpha=max(0.,float(np.sum((y-mu)**2-y)/np.sum(mu**2))); info['alpha']=alpha
   fit=poisson if alpha==0 else sm.GLM(y,X,family=sm.families.NegativeBinomial(alpha=alpha)).fit(maxiter=200,tol=1e-10)
   x=fit.predict(Xt); info['warning_count']=len(ws); info['converged']=bool(fit.converged)
   assert info['converged'] and np.isfinite(x).all() and (x>0).all(); info['iterations']=int(fit.fit_history['iteration']); return x,info
 except Exception as exc:
  info['failure']=str(exc) or type(exc).__name__; return None,info

def fixed_averages(h, y):
    """Archived R15 Equal3, Equal9, SmoothedLast and factorization/Jensen checks."""
    h=np.asarray(h,float); y=np.asarray(y,float)
    def mq(v):return v.sum(axis=1).mean(),(v.sum(axis=0)+.5)/(v.sum()+6)
    m=[mq(v) for v in [h[-1:],h[-3:],h]]; diag3=np.stack([a*b for a,b in m]); cross9=np.stack([a*q for a,_ in m for _,q in m]); eq3=diag3.mean(axis=0); eq9=cross9.mean(axis=0); fact=np.mean([a for a,_ in m])*np.mean([q for _,q in m],axis=0); factorerr=float(np.max(abs(eq9-fact))); assert factorerr<1e-9
    j3=float(np.mean([dev(y,x) for x in diag3])-dev(y,eq3)); j9=float(np.mean([dev(y,x) for x in cross9])-dev(y,eq9)); assert min(j3,j9)>-1e-8
    assert abs(eq3.sum()-np.mean([a for a,_ in m]))<1e-8 and abs(eq9.sum()-eq3.sum())<1e-8
    return {'Equal3':eq3,'Equal9':eq9,'SmoothedLast':diag3[0]},dict(factorization_max_error=factorerr,jensen_gap3=j3,jensen_gap9=j9)
