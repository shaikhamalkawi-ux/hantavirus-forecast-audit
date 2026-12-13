"""One-step reassignment of original integer counts, no recipient capacity or wraparound.
No source data embedded. G = loss B - loss A. TOL=1e-7.
"""
from fractions import Fraction
import mpmath as mp
from collections import defaultdict
mp.mp.dps=80
TOL=mp.mpf('1e-7')
SCENARIOS={'any':(11,'both'),'adjacent':(1,'both'),'next':(1,'later'),'previous':(1,'earlier'),'radius2':(2,'both')}
def coefficients(a,b):
    f=lambda x:mp.mpf(Fraction(str(x)).numerator)/Fraction(str(x)).denominator
    a,b=list(map(f,a)),list(map(f,b))
    assert len(a)==len(b)==12 and min(a+b)>0
    return 2*(mp.fsum(b)-mp.fsum(a)),[2*mp.log(x/z) for x,z in zip(a,b)]
def allowed(i,j,radius,direction):
    return i!=j and abs(i-j)<=radius and (direction=='both' or (j>i if direction=='later' else j<i))
def audit(y,a,b,radius,direction):
    assert len(y)==12 and all(int(t)==t and t>=0 for t in y) and 1<=radius<=11 and direction in ('both','later','earlier')
    K,g=coefficients(a,b);G=K+mp.fsum(v*t for v,t in zip(g,y));side=1 if G>TOL else -1 if G<-TOL else 0
    gains=[]
    for i in range(12):
        opts=[(side*(g[i]-g[j]),j) for j in range(12) if allowed(i,j,radius,direction)];best=max(opts,default=(mp.mpf(0),i),key=lambda x:(x[0],-x[1]))
        if best[0]>0 and y[i]:gains.append((best[0],i,best[1],int(y[i])))
    gains.sort(key=lambda t:(-t[0],t[1],t[2]))
    def at(r):
        rem=r;gain=mp.mpf(0);moves=[]
        for v,i,j,cap in gains:
            q=min(rem,cap);rem-=q;gain+=q*v
            if q:moves.append((i,j,q))
        return side*G-gain,moves
    def first(pred):
        if not side or not pred(at(sum(y))[0]):return None,[]
        lo,hi=0,sum(y)
        while lo<hi:
            mid=(lo+hi)//2
            if pred(at(mid)[0]):hi=mid
            else:lo=mid+1
        assert pred(at(lo)[0]) and (lo==0 or not pred(at(lo-1)[0]))
        return lo,at(lo)[1]
    loss,lw=first(lambda v:v<=TOL);rev,rw=first(lambda v:v< -TOL)
    return dict(G=G,side=side,loss=loss,reverse=rev,loss_moves=lw,reverse_moves=rw,at=at,g=g,K=K,status='tie' if not side else 'impossible' if loss is None else 'finite',full=at(sum(y))[0])
