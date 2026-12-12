"""Data-free R8 historical scenario envelope and two-action diagnostics.
Conditional deterministic sensitivity, not predictive coverage.
"""
import itertools
import numpy as np
from scipy.special import xlogy
from scipy.optimize import linprog
TOL=1e-8

def dev(y,mu):
    y,mu=np.asarray(y,float),np.asarray(mu,float)
    assert y.shape==mu.shape and np.isfinite(y).all() and np.isfinite(mu).all() and (y>=0).all() and (mu>0).all()
    return float(2*np.sum(xlogy(y,y/mu)-y+mu))
def forecast(h,a,q):
    f={'last':h[-1:],'last3':h[-3:],'all':h}
    M=f[a].sum(axis=1).mean();counts=f[q].sum(axis=0)+.5
    return M*counts/counts.sum()
def affine(s,c):return 2*(c.sum()-s.sum()),2*(np.log(s)-np.log(c))
def bounds(h,K,w,kind):
    totals=h.sum(axis=1);lo,hi=totals.min(),totals.max()
    p=h[totals>0]/totals[totals>0,None]
    if not len(p):p=np.ones((1,h.shape[1]))/h.shape[1]
    t=p@w;tlo,thi=t.min(),t.max()
    if kind=='product':
        endpoints=K+np.array([a*b for a,b in itertools.product((lo,hi),(tlo,thi))]);vertices=np.concatenate([lo*p,hi*p])
    else:
        endpoints=K+h@w;vertices=h
    L,U=endpoints.min(),endpoints.max()
    return L,U,vertices,(lo,hi,tlo,thi)
def lpcheck(vertices,K,w,L,U):
    c=vertices@w; n=len(c);a=np.ones((1,n));b=np.ones(1)
    p=linprog(c,A_eq=a,b_eq=b,bounds=(0,None),method='highs');q=linprog(-c,A_eq=a,b_eq=b,bounds=(0,None),method='highs')
    assert p.success and q.success
    err=max(abs(K+p.fun-L),abs(K-q.fun-U));assert err<1e-6
    return err

def decisions(L,U,identical=False):
    cert='S' if L>TOL else 'C' if U<-TOL else 'TIE' if identical else 'UNRESOLVED'
    guard='S' if cert=='S' else 'C';rg_s=max(0.,-L);rg_c=max(0.,U);mm='S' if rg_s<rg_c-TOL else 'C'
    return dict(certificate=cert,guard=guard,minimax=mm,worst_regret_S=rg_s,worst_regret_C=rg_c)

def synthetic_audit():
    rng=np.random.default_rng(11308);N=2500;max_syn=0.
    for i in range(N):
        h=rng.integers(0,40,(rng.integers(2,9),rng.integers(2,13))).astype(float)
        if i%11==0:h[0]=0
        if i%31==0:h[:]=0
        s=rng.uniform(.1,50,h.shape[1]);c=rng.uniform(.1,50,h.shape[1]);
        if i%17==0:c=s.copy()
        K,w=affine(s,c)
        for kind in ['product','joint']:
            L,U,v,_=bounds(h,K,w,kind);d=np.array([dev(y,c)-dev(y,s) for y in v]);er=max(abs(L-d.min()),abs(U-d.max()));max_syn=max(max_syn,er);assert er<1e-7
            # For random convex combination of vertices, verify direct score is in bounds.
            y=rng.dirichlet(np.ones(len(v)))@v;actual=dev(y,c)-dev(y,s);assert L-TOL<=actual<=U+TOL
    return dict(synthetic_panels=N,synthetic_bound_checks=2*N,max_synthetic_direct_error=max_syn)

if __name__ == "__main__":
    print(synthetic_audit())
