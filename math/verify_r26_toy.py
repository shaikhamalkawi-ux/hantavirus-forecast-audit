"""Synthetic-only extract of the R26 reviewer-side algebra verification. No empirical replay."""
import math
import numpy as np

def dev(y,m):
 y=np.asarray(y,float);m=np.asarray(m,float); assert np.all(y>=0) and np.all(m>0)
 return 2*math.fsum(float(a)*math.log(float(a)/float(b))-float(a)+float(b) if a>0 else float(b) for a,b in zip(y.ravel(),m.ravel()))

# New toy tests: expected score contrast, weighted allocation target, domains, movement endpoints.
rng=np.random.default_rng(260113); expected_err=0.;expect_checks=0
for _ in range(300):
 ys=rng.integers(0,100,(5,12));w=rng.uniform(.1,1,5);w/=sum(w);mu=rng.uniform(.1,100,12);nu=rng.uniform(.1,100,12);mean=w@ys
 lhs=math.fsum(float(p)*(dev(y,mu)-dev(y,nu)) for p,y in zip(w,ys));rhs=dev(mean,mu)-dev(mean,nu);expected_err=max(expected_err,abs(lhs-rhs));expect_checks+=1
assert expected_err<1e-8
# Edge case: zero observed total and non-uniform fixed positive means; share undefined, allocation zero.
assert dev(np.zeros(12),np.arange(1,13))==156.
# A new-total constraint can make all admissible points strictly unfavorable at its minimum budget.
s=np.array([2.,2.]);c=np.array([1.,1.]);y=np.array([4.,4.]);At=1.;K0=2*(c.sum()-s.sum());v=2*np.log(s/c);g=K0+At*v[0];assert g<0 and At==1 and abs(At-y.sum())==7
# Continuous vs integer analytic endpoints; exhaustive small integer oracle independent of prior verifier.
integer_checks=0;max_integer=0.
for _ in range(250):
 y=rng.integers(0,5,3);coef=rng.integers(-4,5,3);T=int(rng.integers(0,10));Y=int(y.sum());d=T-Y;B=abs(d)+float(rng.integers(0,12))+.37;r=min(Y,math.floor((B-d)/2));u=r+d
 def endpoint(c):
  x=y.copy();rem=r
  for j in np.argsort(c):
   v=min(rem,int(x[j]));x[j]-=v;rem-=v
  x[int(np.argmax(c))]+=u;assert x.sum()==T and np.abs(x-y).sum()<=B+1e-10
  return int(c@x)
 lo=-endpoint(-coef);hi=endpoint(coef);vals=[coef@np.array([a,b,T-a-b]) for a in range(T+1) for b in range(T-a+1) if np.abs(np.array([a,b,T-a-b])-y).sum()<=B];assert vals
 err=max(abs(lo-min(vals)),abs(hi-max(vals)));max_integer=max(max_integer,err);assert err==0;integer_checks+=1
print({"expected_contrast_toy_checks":expect_checks,"maximum_expected_contrast_residual":expected_err,"integer_exhaustive_toy_checks":integer_checks,"maximum_integer_endpoint_error":float(max_integer),"first_invalidation_example_contrast":g})
