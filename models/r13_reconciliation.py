"""Data-free extract of R13 temporal hierarchy selection and reconciliation."""
import numpy as np
from scipy.special import xlogy
MEM=('last','last3','all'); LEVELS=(12,6,4,3,2,1); TOL=1e-7
SLEVEL={k:np.kron(np.eye(12//k),np.ones((1,k))) for k in LEVELS}; S=np.vstack(list(SLEVEL.values())); assert S.shape==(28,12)
W={'OLS':np.ones(28),'WLS_structural':S.sum(axis=1)}

def D(y,x):
 y=np.asarray(y,float);x=np.asarray(x,float);assert np.all(y>=0) and np.all(x>0) and np.isfinite(x).all()
 return float(2*np.sum(xlogy(y,y/x)-y+x))
def components(y,x):
 d=D(y,x); a=D([sum(y)],[sum(x)]);al=float(2*np.sum(xlogy(y,(y/sum(y))/(x/sum(x))))) if sum(y)>0 else 0.
 assert abs(d-a-al)<1e-7
 return dict(D=d,annual_D=a,allocation_D=al,MAE=float(np.abs(y-x).mean()))
def means(h):
 vs={'last':h[-1:],'last3':h[-3:],'all':h}
 return {k:(v.sum(axis=1).mean(),(v.sum(axis=0)+.5)/(v.sum()+6)) for k,v in vs.items()}
def selection(h,d):
 costs={(a,b):0. for a in MEM for b in MEM}; lev={k:{w:0. for w in MEM} for k in LEVELS}
 for j in range(5+d,len(h)):
  m=means(h[:j-d]);target=h[j]
  for a,b in costs:costs[a,b]+=D(target,m[a][0]*m[b][1])
  for k in LEVELS:
   for w in MEM:lev[k][w]+=D(SLEVEL[k]@target,SLEVEL[k]@(m[w][0]*m[w][1]))
 a,q=min(costs,key=costs.get);c=min(MEM,key=lambda w:costs[w,w]);m=means(h);ch={k:min(MEM,key=lev[k].get) for k in LEVELS}
 assert abs(lev[1][ch[1]]-costs[c,c])<1e-7
 assert ch[1]==c,(ch,c)
 assert ch[12]==a,(ch,a)
 return (a,q,c),m,ch,lev

def reconcile(b, method="OLS"):
    """Apply the two archived R13 reconciliation formulas to an input vector."""
    b=np.asarray(b,float)
    if b.shape!=(28,) or not np.isfinite(b).all() or not (b>0).all():
        raise ValueError("28 finite positive base forecasts required")
    var=W[method]
    A=S/np.sqrt(var)[:,None];v=b/np.sqrt(var);x=np.linalg.lstsq(A,v,rcond=None)[0];other=np.linalg.solve(S.T@(S/var[:,None]),S.T@(b/var)); delta=float(np.max(abs(x-other)));res=float(np.max(abs(S.T@((S@x-b)/var))));assert delta<1e-8 and res<1e-7
    return x, bool(np.isfinite(x).all() and (x>0).all())
