"""Exact restricted adaptive-capacity alpha=1/2 root certificates.
Separate mathematical model; no EPS clipping, no global dynamics/empirical claim.
"""
from dataclasses import dataclass
from fractions import Fraction as F

class ResourceLimit(RuntimeError):pass
class Budget:
    def __init__(self,calls):
        self.limit=calls;self.used=0
    def check(self,*xs):
        self.used+=1
        if self.used>self.limit:raise ResourceLimit("operation budget")
        for x in xs:
            if max(abs(x.numerator).bit_length(),x.denominator.bit_length())>4096:
                raise ResourceLimit("intermediate Fraction bit budget")
        return xs[0] if len(xs)==1 else None
def rational(x):
    if type(x) not in (F,int):raise ValueError("exact Fraction/int required")
    q=F(x)
    if max(abs(q.numerator).bit_length(),q.denominator.bit_length())>256:
        raise ResourceLimit("input Fraction bit budget")
    return q
def trim(p):
    p=list(p)
    while len(p)>1 and not p[-1]:p.pop()
    return tuple(p)
def zero(p):return len(p)==1 and p[0]==0
def der(p,B):
    return trim([B.check(F(i)*v) for i,v in enumerate(p) if i] or [F(0)])
def ev(p,x,B):
    y=F(0)
    for a in reversed(p):y=B.check(B.check(y*x)+a)
    return y
def divrem(a,b,B):
    a=list(trim(a));b=trim(b)
    if zero(b):raise ArithmeticError("zero polynomial divisor")
    q=[F(0)]*max(1,len(a)-len(b)+1)
    while len(a)>=len(b) and not zero(tuple(a)):
        B.check()
        k=len(a)-len(b);t=B.check(a[-1]/b[-1]);q[k]=t
        for j,v in enumerate(b):a[k+j]=B.check(a[k+j]-B.check(t*v))
        a=list(trim(a))
    return trim(q),trim(a)
def monic(p,B):
    if zero(p):return p
    return tuple(B.check(x/p[-1]) for x in p)
def gcd(a,b,B):
    while not zero(b):
        B.check();_,r=divrem(a,b,B);a,b=b,r
    return monic(a,B)
def sf(p,B):
    g=gcd(p,der(p,B),B);q,r=divrem(p,g,B)
    if not zero(r):raise ArithmeticError("not exact squarefree quotient")
    return q,g
def sturm(p,B):
    p=trim(p)
    if len(p)==1:return (p,)
    seq=[p,der(p,B)]
    while True:
        B.check();_,r=divrem(seq[-2],seq[-1],B)
        if zero(r):break
        seq.append(tuple(B.check(-v) for v in r))
    return tuple(seq)
def sign(x):return (x>0)-(x<0)
def oneside(p,x,side,B):
    order=0
    while True:
        y=ev(p,x,B)
        if y:return sign(y)*(side**order)
        if len(p)==1:raise ArithmeticError("zero member in Sturm sequence")
        p=der(p,B);order+=1
def variation(seq,x,side,B):
    ss=[oneside(p,x,side,B) for p in seq]
    return sum(a!=b for a,b in zip(ss,ss[1:]))
def count_open(seq,a,b,B):
    if not a<b:raise ArithmeticError("not an open interval")
    n=variation(seq,a,1,B)-variation(seq,b,-1,B)
    if n<0:raise ArithmeticError("negative Sturm count")
    return n
@dataclass(frozen=True)
class Root:
    lo:F
    hi:F
    multiplicity:int
    branch:str   # ascending or descending at simple root; tangent otherwise
    @property
    def singleton(self):return self.lo==self.hi
@dataclass(frozen=True)
class Certificate:
    status:str
    corner:bool|None
    distinct_interior:int|None
    roots:tuple
    reason:str|None
    checks:int

def certify(pi,A0,kappa,c,*,alpha=F(1,2),max_depth=160,max_calls=20000):
    """Certified count/isolation or explicit all-or-nothing resource HOLD.
    Open brackets exclude endpoints; singleton equality denotes an exact root.
    """
    if type(max_depth) is not int or not 1<=max_depth<=160 or type(max_calls) is not int or not 1<=max_calls<=20000:
        raise ValueError("bounded depth/call limits required")
    B=Budget(max_calls)
    # Domain/type refusal takes precedence over oversized input in a mixed invalid call.
    if any(type(x) not in (int,F) for x in (pi,A0,kappa,c,alpha)):
        raise ValueError("exact rational inputs required")
    if not (0<pi<1 and A0>0 and kappa>=0 and c>0 and alpha==F(1,2)):
        raise ValueError("restricted domain: alpha=1/2, 0<pi<1,A0,c>0,kappa>=0")
    try:
        pi,A0,kappa,c,alpha=map(rational,(pi,A0,kappa,c,alpha))
        b=B.check(1+kappa);K=B.check(B.check(c*c)*B.check((1-pi)**2))
        P=trim((B.check(-B.check(K*B.check(A0*A0))),
                B.check(4*pi-B.check(B.check(2*K)*B.check(A0*b))),
                B.check(-8*pi-B.check(K*B.check(b*b))),
                B.check(4*pi)))
        C0=B.check(B.check(2*pi)/B.check(A0+B.check(b*pi)))
        corner=c>=C0
        p,g=sf(P,B);seq=sturm(p,B)
        gs=sturm(sf(g,B)[0],B) if len(g)>1 else None
        n=count_open(seq,pi,F(1),B)
        if n>2:raise ArithmeticError("restricted theorem count exceeded")
        intervals=[]
        width=F(1,2**48)
        def isolate(a,z,k,depth):
            B.check()
            if not k:return
            if k==1 and z-a<=width:
                intervals.append((a,z));return
            if depth>=max_depth:raise ResourceLimit("subdivision depth")
            m=B.check(B.check(a+z)/2)
            left=count_open(seq,a,m,B);right=count_open(seq,m,z,B)
            exact=ev(p,m,B)==0
            if left+right+int(exact)!=k:raise ArithmeticError("partition count mismatch")
            isolate(a,m,left,depth+1)
            if exact:intervals.append((m,m))
            isolate(m,z,right,depth+1)
        isolate(pi,F(1),n,0)
        if len(intervals)!=n:raise ArithmeticError("incomplete isolation")
        roots=[]
        for a,z in intervals:
            if a==z:
                if not pi<a<1 or ev(p,a,B)!=0:raise ArithmeticError("invalid singleton")
                double=ev(g,a,B)==0
                sl,sr=oneside(P,a,-1,B),oneside(P,a,1,B)
            else:
                if not pi<=a<z<=1 or z-a>width or count_open(seq,a,z,B)!=1:
                    raise ArithmeticError("invalid open root certificate")
                kg=count_open(gs,a,z,B) if gs else 0
                if kg not in (0,1):raise ArithmeticError("gcd membership ambiguity")
                double=kg==1
                sl,sr=oneside(P,a,1,B),oneside(P,z,-1,B)
            if double:
                if sl!=sr or sl!=-1:raise ArithmeticError("invalid tangent sign")
                branch="tangent"
            else:
                if sl==sr:raise ArithmeticError("simple root lacks opposite signs")
                branch="ascending" if sl<sr else "descending"
            roots.append(Root(a,z,2 if double else 1,branch))
        for l,r in zip(roots,roots[1:]):
            if l.hi>r.lo or l.singleton and r.singleton and l.hi==r.lo:
                raise ArithmeticError("overlapping roots")
        return Certificate("CERTIFIED_RESTRICTED_EXACT_ROOTS",corner,n,tuple(roots),None,B.used)
    except ResourceLimit as e:
        return Certificate("HOLD_RESOURCE_LIMIT",None,None,(),str(e),B.used)
