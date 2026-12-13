"""Deterministic fixed-forecast contrast audit. No training or source-specific data.
The comparison is D(y,b)-D(y,a). Numerical strictness: |G|>1e-7.
Continuous zero-crossing and integer loss of strict preference / reversal are separate.
"""
import math
import numpy as np
from scipy.optimize import linprog, milp, Bounds, LinearConstraint
from scipy.special import xlogy
TOL=1e-7

def parts(y,m):
    y,m=np.asarray(y,float),np.asarray(m,float)
    if y.shape!=m.shape or y.ndim!=1 or not len(y) or not np.isfinite(y).all() or not np.isfinite(m).all() or (y<0).any() or (m<=0).any(): raise ValueError('Invalid observations or positive means')
    Y,M=y.sum(),m.sum(); D=2*np.sum(xlogy(y,y/m)-y+m); A=2*(float(xlogy(Y,Y/M))-Y+M); S=2*np.sum(xlogy(y,(y/Y)/(m/M))) if Y else 0.
    assert abs(D-A-S)<1e-6
    return float(D),float(A),float(S)

def contrast(a,b):
    a,b=np.asarray(a,float),np.asarray(b,float)
    if a.shape!=b.shape or a.ndim!=1 or not len(a) or not np.isfinite(a).all() or not np.isfinite(b).all() or (a<=0).any() or (b<=0).any(): raise ValueError('Positive finite forecasts required')
    return 2*math.fsum(float(x)-float(y) for x,y in zip(b,a)),2*(np.log(a)-np.log(b))

def endpoint(y,g,A,B,maximize=True,integer=False):
    y=np.asarray(y,float);g=np.asarray(g,float);Y=float(y.sum());A=float(A);B=float(B);d=A-Y
    if y.shape!=g.shape or y.ndim!=1 or not len(y) or (y<0).any() or not np.isfinite(y).all() or not np.isfinite(g).all() or not math.isfinite(A) or not math.isfinite(B) or A<0 or B<abs(d): raise ValueError('Infeasible or invalid movement set')
    if integer and (not np.array_equal(y,np.rint(y)) or A!=round(A)):raise ValueError('Integer counts required')
    c=g if maximize else -g
    r=min(Y,(B-d)/2);r=math.floor(r) if integer else r
    z=y.copy();left=r
    for i in np.argsort(c,kind='stable'):
        take=min(z[i],left);z[i]-=take;left-=take
    z[np.argmax(c)]+=r+d
    assert abs(z.sum()-A)<1e-6 and np.min(z)>=0 and np.abs(z-y).sum()<=B+1e-6
    return z

def independent_extreme(y,g,A,B,maximize,integer):
    # Independent formulation with z and absolute-deviation auxiliary t.
    y=np.asarray(y,float);g=np.asarray(g,float);n=len(y);I=np.eye(n)
    U=np.vstack([np.c_[I,-I],np.c_[-I,-I],np.r_[np.zeros(n),np.ones(n)][None,:]])
    rhs=np.r_[y,-y,B];E=np.r_[np.ones(n),np.zeros(n)][None,:];obj=np.r_[(-1 if maximize else 1)*g,np.zeros(n)]
    if integer:
        q=milp(obj,integrality=np.r_[np.ones(n),np.zeros(n)],bounds=Bounds(np.zeros(2*n),np.full(2*n,np.inf)),constraints=[LinearConstraint(U,-np.inf,rhs),LinearConstraint(E,A,A)],options={'mip_rel_gap':0.0})
    else:q=linprog(obj,A_ub=U,b_ub=rhs,A_eq=E,b_eq=[A],bounds=(0,None),method='highs')
    if not q.success:raise RuntimeError(q.message)
    z=q.x[:n];z=np.rint(z) if integer else z
    assert np.abs(z-y).sum()<=B+1e-5 and abs(z.sum()-A)<=1e-5 and z.min()>=-1e-7
    return z

def analyze(y,a,b,tol=TOL,high_precision=None):
    y=np.asarray(y,float);a=np.asarray(a,float);b=np.asarray(b,float)
    if not np.array_equal(y,np.rint(y)) or np.min(y)<0:raise ValueError('Integer observed counts required')
    pa,pb=parts(y,a),parts(y,b);K,g=contrast(a,b);Y=int(y.sum())
    def G(z):return float(K+g@z)
    def precise(z):return float(high_precision(z)) if high_precision else G(z)
    G0=precise(y);assert abs(G0-(pb[0]-pa[0]))<1e-6
    side=1 if G0>tol else -1 if G0<-tol else 0
    result=dict(Y=Y,total_a=float(a.sum()),total_b=float(b.sum()),D_a=pa[0],annual_a=pa[1],allocation_a=pa[2],D_b=pb[0],annual_b=pb[1],allocation_b=pb[2],G=G0,initial='A' if side==1 else 'B' if side==-1 else 'tie',full_lower=precise(endpoint(y,g,Y,2*Y,False,True)),full_upper=precise(endpoint(y,g,Y,2*Y,True,True)),continuous_zero=None,continuous_loss=None,integer_loss=None,integer_reverse=None,loss_witness=None,reverse_witness=None)
    if not side:result['status']='initial_tie';return result
    def worst(r,integer=False):
        z=endpoint(y,g,Y,2*r,side<0,integer);return side*precise(z),z
    # At fixed Y the adverse curve is continuous piecewise linear in moved mass.
    c=side*g;order=np.argsort(-c,kind='stable');knots=sorted(set([0,Y]+[int(v) for v in np.cumsum(y[order])]))
    def cross(level):
        for i in range(1,len(knots)):
            r0,r1=knots[i-1:i+1];v0,v1=worst(r0)[0],worst(r1)[0]
            if v0<=level:return float(r0)
            if v1<=level:return float(r0+(r1-r0)*(v0-level)/(v0-v1))
        return None
    result['continuous_zero']=cross(0.);result['continuous_loss']=cross(tol)
    def integer_first(test):
        if not test(worst(Y,True)[0]):return None,None
        lo,hi=0,Y
        while lo<hi:
            m=(lo+hi)//2
            if test(worst(m,True)[0]):hi=m
            else:lo=m+1
        val,z=worst(lo,True);assert test(val) and (lo==0 or not test(worst(lo-1,True)[0]))
        return lo,[int(x) for x in z]
    r,z=integer_first(lambda v:v<=tol);rr,zz=integer_first(lambda v:v<-tol)
    result.update(integer_loss=r,integer_reverse=rr,loss_witness=z,reverse_witness=zz,status='invalidation_possible' if r is not None else 'invalidation_impossible')
    return result
