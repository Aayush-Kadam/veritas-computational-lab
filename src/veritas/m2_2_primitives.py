"""M2.2 primitive tournament: rational buyer heterogeneity versus seller benefits."""
from dataclasses import dataclass
from math import comb
from .m2_1_heterogeneous import (
    Distribution, audit_derivatives, audit_probability, catalogue_roots,
    evidence_mass, posterior,
)

EPS=1e-12


class BuyerThresholdDistribution:
    name="buyer-threshold"
    def cdf(self,z): raise NotImplementedError
    def pdf(self,z): raise NotImplementedError
    def describe(self): return self.name


@dataclass(frozen=True)
class PowerThresholds(BuyerThresholdDistribution):
    """Beta(alpha,1): G(z)=z^alpha on [0,1]. Uniform is alpha=1."""
    alpha: float=1.0
    name="power"
    def __post_init__(self):
        if self.alpha<=0: raise ValueError("alpha must be positive")
    def cdf(self,z):
        if z<=0:return 0.0
        if z>=1:return 1.0
        return z**self.alpha
    def pdf(self,z): return 0.0 if z<=0 or z>=1 else self.alpha*z**(self.alpha-1)
    def describe(self): return f"Beta({self.alpha:g},1)"


@dataclass(frozen=True)
class IntegerBetaThresholds(BuyerThresholdDistribution):
    """Dependency-free Beta(a,b), with positive integer parameters."""
    a:int=2
    b:int=2
    name="beta"
    def __post_init__(self):
        if self.a<1 or self.b<1: raise ValueError("a,b must be positive")
    def cdf(self,z):
        if z<=0:return 0.0
        if z>=1:return 1.0
        n=self.a+self.b-1
        return sum(comb(n,j)*z**j*(1-z)**(n-j) for j in range(self.a,n+1))
    def pdf(self,z):
        if z<=0 or z>=1:return 0.0
        coef=1.0
        for j in range(1,self.a+self.b):coef*=j
        for j in range(1,self.a):coef/=j
        for j in range(1,self.b):coef/=j
        return coef*z**(self.a-1)*(1-z)**(self.b-1)
    def describe(self):return f"Beta({self.a},{self.b})"


def posterior_derivative(pi,x):
    M=evidence_mass(pi,x)
    return -pi*(1-pi)/M**2


def demand(x,buyers,pi=.3): return buyers.cdf(posterior(pi,x))


def demand_derivative(x,buyers,pi=.3):
    mu=posterior(pi,x)
    return buyers.pdf(mu)*posterior_derivative(pi,x)


def effective_sale_probability(x,A,buyers,pi=.3,lam=1.0,technology="rational"):
    q=audit_probability(x,A,pi,lam,technology)
    return (1-q)*demand(x,buyers,pi)


def effective_sale_derivative(x,A,buyers,pi=.3,lam=1.0,technology="rational"):
    q,qx,_,_=audit_derivatives(x,A,pi,lam,technology)
    D=demand(x,buyers,pi); Dx=demand_derivative(x,buyers,pi)
    return -qx*D+(1-q)*Dx


def force_decomposition(x,A,buyers,pi=.3,lam=1.0,technology="rational"):
    q,qx,_,_=audit_derivatives(x,A,pi,lam,technology)
    mu=posterior(pi,x); mux=posterior_derivative(pi,x)
    congestion=(-qx)*buyers.cdf(mu)
    discipline=(1-q)*buyers.pdf(mu)*(-mux)
    return {"congestion":congestion,"discipline":discipline,"net":congestion-discipline}


def seller_threshold_a(x,c,A,buyers,pi=.3,lam=1.0,technology="rational"):
    H=effective_sale_probability(x,A,buyers,pi,lam,technology)
    return float("inf") if H<=EPS else c/H


def response_a(x,c,A,sellers:Distribution,buyers,pi=.3,lam=1.0,technology="rational"):
    return min(1.0,max(0.0,1-sellers.cdf(seller_threshold_a(x,c,A,buyers,pi,lam,technology))))


def response_a_derivative(x,c,A,sellers:Distribution,buyers,pi=.3,lam=1.0,technology="rational"):
    H=effective_sale_probability(x,A,buyers,pi,lam,technology)
    if H<=EPS:return 0.0
    r=c/H; Hp=effective_sale_derivative(x,A,buyers,pi,lam,technology)
    return sellers.pdf(r)*c*Hp/H**2


def equilibria_a(c,A,sellers,buyers,pi=.3,lam=1.0,technology="rational",grid=4001,tol=1e-8):
    T=lambda x:response_a(x,c,A,sellers,buyers,pi,lam,technology)
    Tp=lambda x:response_a_derivative(x,c,A,sellers,buyers,pi,lam,technology)
    roots=catalogue_roots(lambda x:T(x)-x,lambda x:Tp(x)-1,grid=grid,tol=tol)
    return [{"x":x,"slope":Tp(x),"stable":abs(Tp(x))<1,"demand":demand(x,buyers,pi),"posterior":posterior(pi,x),"residual":abs(T(x)-x)} for x in roots]


def response_b(x,c,b,A,sellers:Distribution,buyers,pi=.3,lam=1.0,technology="rational"):
    """Common non-purchase benefit b; deliberately minimal Model B."""
    H=effective_sale_probability(x,A,buyers,pi,lam,technology)
    if b>=c:return 1.0
    if H<=EPS:return 0.0
    return min(1.0,max(0.0,1-sellers.cdf((c-b)/H)))


def equilibria_b(c,b,A,sellers,buyers,pi=.3,lam=1.0,technology="rational",grid=4001,tol=1e-8):
    T=lambda x:response_b(x,c,b,A,sellers,buyers,pi,lam,technology)
    roots=catalogue_roots(lambda x:T(x)-x,grid=grid,tol=tol)
    return [{"x":x,"demand":demand(x,buyers,pi),"residual":abs(T(x)-x)} for x in roots]
