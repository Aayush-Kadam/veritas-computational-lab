"""M2.1: heterogeneous deceptive entry under verification congestion.

The central equilibrium object is T(x)=1-F(c/(1-q(x;A))).  The module avoids
black-box solvers: roots are catalogued on the unit interval by bracketing plus
stationary/tangent-root checks, and all reported roots are residual-verified.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import erf, exp, factorial, isfinite, log, pi as PI, sqrt
from typing import Callable, Iterable


EPS = 1e-12


class Distribution:
    name = "distribution"
    def cdf(self, r: float) -> float: raise NotImplementedError
    def pdf(self, r: float) -> float: raise NotImplementedError
    def describe(self) -> str: return self.name


@dataclass(frozen=True)
class UniformReturns(Distribution):
    low: float = 0.0
    high: float = 2.0
    name = "uniform"
    def __post_init__(self):
        if self.high <= self.low: raise ValueError("high must exceed low")
    def cdf(self, r): return 0.0 if r <= self.low else 1.0 if r >= self.high else (r-self.low)/(self.high-self.low)
    def pdf(self, r): return 1/(self.high-self.low) if self.low < r < self.high else 0.0
    def describe(self): return f"Uniform({self.low:g},{self.high:g})"


@dataclass(frozen=True)
class LognormalReturns(Distribution):
    mu: float = 0.0
    sigma: float = 0.6
    name = "lognormal"
    def __post_init__(self):
        if self.sigma <= 0: raise ValueError("sigma must be positive")
    def cdf(self, r): return 0.0 if r <= 0 else .5*(1+erf((log(r)-self.mu)/(self.sigma*sqrt(2))))
    def pdf(self, r): return 0.0 if r <= 0 else exp(-.5*((log(r)-self.mu)/self.sigma)**2)/(r*self.sigma*sqrt(2*PI))
    def describe(self): return f"Lognormal(mu={self.mu:g},sigma={self.sigma:g})"


@dataclass(frozen=True)
class GammaReturns(Distribution):
    """Erlang benchmark (integer shape) gives a dependency-free exact CDF."""
    shape: int = 3
    scale: float = 0.45
    name = "gamma"
    def __post_init__(self):
        if self.shape < 1 or int(self.shape) != self.shape or self.scale <= 0:
            raise ValueError("shape must be a positive integer and scale positive")
    def cdf(self, r):
        if r <= 0: return 0.0
        if r == float("inf"): return 1.0
        z=r/self.scale
        return 1-exp(-z)*sum(z**j/factorial(j) for j in range(self.shape))
    def pdf(self, r): return 0.0 if r <= 0 or r == float("inf") else r**(self.shape-1)*exp(-r/self.scale)/(factorial(self.shape-1)*self.scale**self.shape)
    def describe(self): return f"Gamma(k={self.shape},theta={self.scale:g})"


@dataclass(frozen=True)
class DegenerateReturns(Distribution):
    value: float = 1.0
    name = "degenerate"
    def cdf(self, r): return 0.0 if r < self.value else 1.0
    def pdf(self, r): return 0.0


def evidence_mass(pi: float, x: float) -> float: return pi+(1-pi)*x


def audit_probability(x, A, pi=.3, lam=1.0, technology="rational"):
    M=evidence_mass(pi,x)
    if technology == "hard": return min(1.0,A/M)
    if technology == "rational": return A/(A+lam*M)
    if technology == "exponential": return exp(-lam*M/A)
    if technology == "constant": return min(1.0,max(0.0,A))
    raise ValueError(f"unknown technology {technology}")


def audit_derivatives(x, A, pi=.3, lam=1.0, technology="rational"):
    """Return q, q_x, q_A, q_xx away from hard-cap kink."""
    b=1-pi; M=evidence_mass(pi,x)
    if technology == "hard":
        if A >= M: return 1.0,0.0,0.0,0.0
        return A/M,-A*b/M**2,1/M,2*A*b*b/M**3
    if technology == "rational":
        d=A+lam*M
        return A/d,-A*lam*b/d**2,lam*M/d**2,2*A*lam*lam*b*b/d**3
    if technology == "exponential":
        q=exp(-lam*M/A); h=lam*b/A
        return q,-h*q,q*lam*M/A**2,h*h*q
    if technology == "constant": return min(1.0,max(0.0,A)),0.0,0.0,0.0
    raise ValueError(f"unknown technology {technology}")


def participation_threshold(x,c,A,pi=.3,lam=1.0,technology="rational"):
    q=audit_probability(x,A,pi,lam,technology)
    return float("inf") if q >= 1-EPS else c/(1-q)


def response(x,c,A,distribution: Distribution,pi=.3,lam=1.0,technology="rational",fee=0.0):
    r=participation_threshold(x,c+fee,A,pi,lam,technology)
    return min(1.0,max(0.0,1-distribution.cdf(r)))


def response_derivative(x,c,A,distribution: Distribution,pi=.3,lam=1.0,technology="rational",fee=0.0):
    q,qx,_,_=audit_derivatives(x,A,pi,lam,technology)
    if q >= 1-EPS: return 0.0
    r=(c+fee)/(1-q)
    return -(c+fee)*distribution.pdf(r)*qx/(1-q)**2


def response_second_derivative(x,c,A,distribution: Distribution,pi=.3,lam=1.0,technology="rational",fee=0.0,h=1e-5):
    lo=max(0,x-h); hi=min(1,x+h)
    return (response_derivative(hi,c,A,distribution,pi,lam,technology,fee)-response_derivative(lo,c,A,distribution,pi,lam,technology,fee))/(hi-lo)


def _buyer_indifference_threshold(pi,g,loss):
    # Do not clip the actual cutoff when testing buyer optimality: if it is
    # above one, even the highest feasible entry has strictly positive surplus.
    return pi*g/((1-pi)*loss)

def trust_threshold(pi,g,loss):
    """Feasible-domain clipped threshold for plots and legacy reporting."""
    return min(1.0,_buyer_indifference_threshold(pi,g,loss))
def posterior(pi,x): return pi/evidence_mass(pi,x)
def trust_state(pi,x,g,loss): return "high" if x < _buyer_indifference_threshold(pi,g,loss) else "low"


def buyer_aware_response(x,c,A,distribution,pi=.3,lam=1.0,technology="rational",g=2.0,loss=2.0,purchase_at_indifference=0.0):
    """Entry response when a Bayesian buyer can reject unverified evidence.

    Below x_T the buyer purchases unverified claims. Above x_T the buyer rejects,
    so a low type's return is zero and positive fabrication cost implies no entry.
    At x_T the buyer may mix with the supplied purchase probability.
    """
    xt=_buyer_indifference_threshold(pi,g,loss)
    if xt > 1 or x < xt-EPS: p=1.0
    elif x > xt+EPS: p=0.0
    else: p=min(1.0,max(0.0,purchase_at_indifference))
    q=audit_probability(x,A,pi,lam,technology)
    if p*(1-q)<=EPS: return 0.0
    return min(1.0,max(0.0,1-distribution.cdf(c/(p*(1-q)))))


def _bisect(fun,a,b,tol=1e-11,max_iter=100):
    fa,fb=fun(a),fun(b)
    if abs(fa)<tol:return a
    if abs(fb)<tol:return b
    if fa*fb>0: raise ValueError("root not bracketed")
    for _ in range(max_iter):
        m=(a+b)/2; fm=fun(m)
        if abs(fm)<tol or b-a<tol:return m
        if fa*fm<=0:b,fb=m,fm
        else:a,fa=m,fm
    return (a+b)/2


def catalogue_roots(fun: Callable[[float],float], derivative: Callable[[float],float]|None=None, grid=4001, tol=1e-8):
    """All sign-changing/boundary roots plus tangent roots confirmed by residual."""
    xs=[i/(grid-1) for i in range(grid)]; gs=[fun(x) for x in xs]; roots=[]
    def add(z):
        if -tol<=z<=1+tol and abs(fun(min(1,max(0,z))))<=tol and all(abs(z-r)>2e-6 for r in roots): roots.append(min(1,max(0,z)))
    if abs(gs[0])<=tol:add(0.0)
    if abs(gs[-1])<=tol:add(1.0)
    for i in range(grid-1):
        if gs[i]*gs[i+1]<0:add(_bisect(fun,xs[i],xs[i+1],tol/10))
    # Tangencies do not change sign. Search local residual minima, then Newton.
    for i in range(1,grid-1):
        if abs(gs[i])<=abs(gs[i-1]) and abs(gs[i])<=abs(gs[i+1]) and abs(gs[i])<1e-3:
            z=xs[i]
            for _ in range(30):
                d=(derivative(z) if derivative else (fun(min(1,z+1e-6))-fun(max(0,z-1e-6)))/(min(1,z+1e-6)-max(0,z-1e-6)))
                if abs(d)<1e-12: break
                zn=min(1,max(0,z-fun(z)/d))
                if abs(zn-z)<1e-12: z=zn; break
                z=zn
            add(z)
    return sorted(roots)


def equilibria(c,A,distribution,pi=.3,lam=1.0,technology="rational",fee=0.0,tol=1e-8,grid=4001):
    T=lambda x:response(x,c,A,distribution,pi,lam,technology,fee)
    Tp=lambda x:response_derivative(x,c,A,distribution,pi,lam,technology,fee)
    roots=catalogue_roots(lambda x:T(x)-x,lambda x:Tp(x)-1,grid=grid,tol=tol)
    return [{"x":x,"slope":Tp(x),"stable":abs(Tp(x))<1,"residual":abs(T(x)-x)} for x in roots]


def bayesian_equilibria(c,A,distribution,pi=.3,lam=1.0,technology="rational",g=2.0,loss=2.0,tol=1e-8,grid=4001):
    """Equilibria of the full seller-entry/buyer-purchase game.

    Interior latent-map roots are admissible only strictly below x_T.  At x_T,
    buyer mixing can support entry if the full-purchase response reaches x_T.
    No equilibrium can lie above x_T when c>0.
    """
    xt=_buyer_indifference_threshold(pi,g,loss)
    out=[]
    for e in equilibria(c,A,distribution,pi,lam,technology,tol=tol,grid=grid):
        if xt > 1 or e["x"] < xt-tol:
            out.append({**e,"buyer_purchase":1.0,"kind":"high-trust"})
    # A mixing solution requires a genuine indifference cutoff in [0,1].
    # Never apply the clipped display threshold as a buyer indifference point.
    if 0 <= xt <= 1 and response(xt,c,A,distribution,pi,lam,technology) >= xt-tol:
        lo,hi=0.0,1.0
        for _ in range(80):
            p=(lo+hi)/2
            z=buyer_aware_response(xt,c,A,distribution,pi,lam,technology,g,loss,p)
            if z < xt: lo=p
            else: hi=p
        p=(lo+hi)/2
        residual=abs(buyer_aware_response(xt,c,A,distribution,pi,lam,technology,g,loss,p)-xt)
        # A discontinuous return distribution may not admit this mixing
        # representation. Report only a residual-verified equilibrium.
        if residual <= tol:
            out.append({"x":xt,"slope":float("nan"),"stable":False,"residual":residual,"buyer_purchase":p,"kind":"trust-boundary"})
    return sorted(out,key=lambda z:z["x"])


def uniform_rational_polynomial(distribution: UniformReturns,c,A,pi=.3,lam=1.0):
    """Coefficients a,b,d of the unclipped interior quadratic a*x^2+b*x+d=0."""
    D=distribution.high-distribution.low; B=distribution.high-c; s=1-pi
    # (D*x-B)*(pi+s*x)+c*A/lam=0
    return D*s, D*pi-B*s, -B*pi+c*A/lam


def fold_residual(x,c,A,distribution,pi=.3,lam=1.0,technology="rational"):
    return response(x,c,A,distribution,pi,lam,technology)-x, response_derivative(x,c,A,distribution,pi,lam,technology)-1


def verification_mec(x,A,pi=.3,lam=1.0,technology="rational",loss=1.0,k=0.0):
    """Congestion harm per marginal low-quality entrant, excluding own harm.

    Existing deceivers generate extra undetected bad trade x*(-q_x)*loss.
    The audit-resource reallocation term k*M*q_x/(1-pi) can offset that harm.
    """
    _,qx,_,_=audit_derivatives(x,A,pi,lam,technology)
    M=evidence_mass(pi,x)
    return x*(-qx)*loss + k*M*qx/(1-pi)


def welfare(x,c,A,pi=.3,lam=1.0,technology="rational",g=2.0,loss=2.0,k=.1,honest_trade=True):
    q=audit_probability(x,A,pi,lam,technology); M=evidence_mass(pi,x)
    trust=trust_state(pi,x,g,loss)=="high"
    good_trade=pi*g if (trust or honest_trade) else pi*q*g
    bad_loss=(1-pi)*x*(1-q)*loss
    fabrication=(1-pi)*x*c
    verification=k*q*M
    return good_trade-bad_loss-fabrication-verification


def social_optimum(c,A,pi=.3,lam=1.0,technology="rational",g=2.0,loss=2.0,k=.1,grid=10001):
    vals=[(welfare(i/(grid-1),c,A,pi,lam,technology,g,loss,k),i/(grid-1)) for i in range(grid)]
    w,x=max(vals)
    return {"x":x,"welfare":w}


def pigouvian_fee(x,A,pi=.3,lam=1.0,technology="rational",loss=2.0,k=.1):
    return max(0.0,verification_mec(x,A,pi,lam,technology,loss,k))


def continuation(values: Iterable[float],parameter: str,*,c,A,distribution,pi=.3,lam=1.0,technology="rational",g=2.0,loss=2.0):
    out=[]
    for value in values:
        cc=value if parameter=="c" else c; aa=value if parameter=="A" else A
        for e in equilibria(cc,aa,distribution,pi,lam,technology):
            out.append({**e,parameter:value,"posterior":posterior(pi,e["x"]),"trust":trust_state(pi,e["x"],g,loss)})
    return out
