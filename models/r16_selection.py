"""Data-free extract of R16 chronological selection and single-fold deletion diagnostic."""
import numpy as np
from scipy.special import xlogy
TOL=1e-7
diags=[0,4,8]

def dev(y,x):
 y,x=np.asarray(y,float),np.asarray(x,float); assert (x>0).all() and np.isfinite(x).all() and (y>=0).all()
 return float(2*np.sum(xlogy(y,y)-xlogy(y,x)-y+x))
def means(h):
 v=[h[-1:],h[-3:],h]; m=[a.sum(axis=1).mean() for a in v]; q=[(a.sum(axis=0)+.5)/(a.sum()+6) for a in v]; return np.stack([a*b for a in m for b in q])
def selection(h,d):
 fold=np.array([[dev(h[j],x) for x in means(h[:j-d])] for j in range(5+d,len(h))]).reshape(-1,9)
 n=len(fold); total=fold.sum(axis=0); p=int(np.argmin(total)); c=diags[int(np.argmin(total[diags]))]; rivals=[r for r in range(9) if r!=p]
 diff=fold[:,rivals]-fold[:,[p]]; full=diff.sum(axis=0)
 # Include full and single-fold omissions; no deletion of historical training observations.
 margins=full-np.maximum(0,diff.max(axis=0)) if n else full
 ix=int(np.argmin(margins)); r=rivals[ix]; cert=float(margins[ix]); witness=int(np.argmax(diff[:,ix])) if n and diff[:,ix].max()>0 else -1
 brute=np.vstack([total]+[np.delete(fold,i,axis=0).sum(axis=0) for i in range(n)])
 rival_brute=brute[:,rivals]-brute[:,[p]]; assert abs(cert-rival_brute.min())<1e-7
 stable=bool(n>=3 and cert>TOL); label='insufficient' if n<3 else ('stable_' if stable else 'unstable_')+('diagonal' if p in diags else 'off_diagonal')
 x=means(h); distinct=bool(np.max(np.abs(x[p]-x[c]))>1e-9); take=stable and p not in diags and distinct
 return fold,p,c,cert,r,witness,label,distinct,take,x
