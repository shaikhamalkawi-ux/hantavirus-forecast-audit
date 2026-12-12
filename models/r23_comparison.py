"""Data-free R23 fixed-library comparison, weighting, and deterministic rounding bounds.
No source observations, published forecast values, or private output records are embedded.
"""
import itertools
import numpy as np
from scipy.special import xlogy

def dev(y,m):
 y=np.asarray(y,float);m=np.asarray(m,float);assert np.all(y>=0) and np.all(m>0)
 return float(2*np.sum(xlogy(y,y/m)-y+m))

def fixed_library(h,y):
    h=np.asarray(h,float);y=np.asarray(y,float);Y=y.sum();assert Y>0
    mem=['last','last3','all'];rows=[]
    parts={'last':h[-1:],'last3':h[-3:],'all':h};m={k:float(np.mean(v.sum(axis=1))) for k,v in parts.items()};q={k:(v.sum(axis=0)+.5)/(v.sum()+6) for k,v in parts.items()};costs={}
    for a,c in itertools.product(mem,repeat=2):
        f=m[a]*q[c];D=dev(y,f);A=dev([Y],[m[a]]);B=float(2*np.sum(xlogy(y,(y/Y)/q[c])));assert abs(D-A-B)<1e-8;costs[a,c]=D
        rows.append(dict(annual_window=a,allocation_window=c,D=D,annual_D=A,allocation_D=B,Y=Y))
    F=min(costs.values());C=min(costs[w,w] for w in mem)
    return rows,F,C

def weighting(sy,s,c):
    """Same-series positive-total comparison; no cross-series pooling."""
    sy,s,c=map(lambda v:np.asarray(v,float),(sy,s,c))
    assert sy.shape==s.shape==c.shape and (sy>0).all()
    S=s.sum();C=c.sum();u=(s/sy).mean();v=(c/sy).mean()
    return dict(sum_gain_pct=100*(C-S)/C if C else None,mean_year_D_per_case_separate=u,mean_year_D_per_case_shared=v,equal_year_ratio_gain_pct=100*(v-u)/v if v else None,sign_preserved=bool(np.sign(C-S)==np.sign(v-u)))

def rounding_bounds(y,p):
    """Archived R23 rounding interval of +/-0.005, not a confidence interval."""
    y,p=np.asarray(y,float),np.asarray(p,float);assert y.shape==p.shape
    lo=p-.005;hi=p+.005;assert (lo>0).all();dl=sum(dev([yy],[float(np.clip(yy,l,u))]) for yy,l,u in zip(y,lo,hi));du=sum(max(dev([yy],[l]),dev([yy],[u])) for yy,l,u in zip(y,lo,hi));al=dev([y.sum()],[float(np.clip(y.sum(),lo.sum(),hi.sum()))]);au=max(dev([y.sum()],[lo.sum()]),dev([y.sum()],[hi.sum()]));D=dev(y,p);A=dev([y.sum()],[p.sum()])
    return dict(D=D,D_lower=dl,D_upper=du,A=A,A_lower=al,A_upper=au)

def contrast_bounds(x,z):
    GL=x['D_lower']-z['D_upper'];GU=x['D_upper']-z['D_lower'];AL=x['A_lower']-z['A_upper'];AU=x['A_upper']-z['A_lower'];BL=GL-AU;BU=GU-AL
    return dict(gain=(GL,GU),annual_gain=(AL,AU),allocation_gain=(BL,BU),allocation_share=(1-AU/GL,1-AL/GU) if GL>0 and AL>0 else None)
