"""Data-free extract of R5 opportunity/shortfall identities."""
import numpy as np
from scipy.special import xlogy
MEM=("last","last3","all")
TOL=1e-8

def dev(y,mu):
    y=np.asarray(y,float);mu=np.asarray(mu,float);return 2*np.sum(xlogy(y,y/mu)-y+mu)
def pred(h):
    result={}
    for k,v in zip(MEM,(h[-1:],h[-3:],h)):
        result[k]=(v.sum(axis=1).mean(),(v.sum(axis=0)+.5)/(v.sum()+6))
    return result

def components(y,f):
    Y=y.sum(); A=np.array([dev([Y],[f[k][0]]) for k in MEM]); S=np.array([2*np.sum(xlogy(y,(y/Y)/f[k][1])) if Y else 0. for k in MEM]);return A,S

def identity(A,S,a,b,k):
    direct=A[:,None]+S[None,:];F=A.min()+S.min();C=np.diag(direct).min();O=C-F
    Rs=direct[a,b]-F;Rc=direct[k,k]-C;gain=direct[k,k]-direct[a,b]
    assert min(O,Rs,Rc)>=-TOL
    assert abs(gain-(O+Rc-Rs))<TOL*max(1,abs(gain),abs(O),abs(Rc),abs(Rs))
    if O<=TOL:assert np.min((A-A.min())+(S-S.min()))<=TOL*2
    if np.any((A-A.min()<=TOL/2)&(S-S.min()<=TOL/2)):assert O<=TOL*2
    return F,C,O,Rs,Rc,gain
