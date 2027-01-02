# M2.5 exact capacity-root certificate (restricted research extension)

This additive module does not modify the M2.4 supplied-interior-root
diagnostic, historical numerical results, model-generated experiments,
browser/Streamlit controls, or prior manuscript. It certifies roots of
one mathematical model, not a universal root solver.

## Model and complete count

Use rational audit with lambda=1, uniform seller returns on [0,2], and
power-distributed buyer thresholds, with contemporaneous capacity
A(x)=A0+kappa*M(x). Assume 0<pi<1, A0>0, kappa>=0, seller cost c>0
and alpha=1/2 for the exact implementation. Let b=1+kappa and
m=M(x)=pi+(1-pi)*x. The exact mathematical transaction probability is

    H(m)=pi^alpha*m^(1-alpha)/(A0+b*m).

The exact clipped response is T(x)=max(0,1-c/(2*H(m))).
x=1 is never an equilibrium for positive cost. x=0 is an equilibrium iff
c>=C0=2*pi/(A0+b*pi). The interior equilibrium equation is c=C(m) with

    C(m)=2*pi^alpha*(1-m)*m^(1-alpha)/((1-pi)*(A0+b*m)).

For alpha>=1, C is strictly decreasing. For 0<alpha<1, its logarithmic
derivative has the sign of

    Q=A0*((1-alpha)-(2-alpha)*m)-b*(alpha*m+(1-alpha)*m*m).

Q is strictly decreasing on m>0. If Q(pi)<=0 the cost curve decreases;
otherwise it has a unique interior maximum Cmax, increasing then decreasing.
The decreasing case has one interior root for c<C0 and corner only for
c>=C0. In the hump case: c<C0 gives one interior root; c=C0 gives corner
plus one interior; C0<c<Cmax gives corner plus two interiors; c=Cmax
gives corner plus one double interior root; c>Cmax gives corner only.
Hence there are at most two distinct interior roots in these primitives.
A larger kappa weakly shrinks the parameter region permitting a hump,
not necessarily the number of roots at a fixed cost.

For exact rational alpha=1/2, both sides of the interior equation are
positive and squaring is equivalent:

    P(m)=4*pi*m*(1-m)^2-c^2*(1-pi)^2*(A0+b*m)^2=0.

The rational polynomial certificate counts distinct roots strictly in
(pi,1) via squarefree Sturm variation and one-sided signs. Each isolated
root is a rational singleton or an open interval of width at most 2^-48.
The reported coordinates are m, not x; convert via x=(m-pi)/(1-pi).
Gcd membership flags multiplicity two, not a second distinct root.
Resource bounds are 256-bit input fractions, 4096-bit intermediate
fractions, 20,000 checked operations and 160 bisection levels; exhaustion
returns HOLD with no partial count. Unsupported primitives are refused.
No guarantee of success for every arbitrary rational input.

## Reproduction and evidence

```python
from fractions import Fraction as F
from veritas.m2_5_exact_capacity_roots import certify

result = certify(F(1,16),F(10,27),F(1),F(4,15))
print(result)
```

```text
python -m pytest -q tests/test_m2_5_exact_capacity_roots.py
```

The previous isolated private source validation ran 5/5 test methods and
the fixed 525-case rational grid. Count classes (corner, distinct
interiors) were (False,1):333, (True,0):185, (True,2):6, (True,1):1.
A distinct exact quadratic-field oracle independently reproduced those
aggregate counts, including the tangent. Boundary, extremely close
root-pair, exact midpoint and resource-HOLD controls were exercised.
Only aggregate receipts were archived, not each individual certificate;
the independent review was not a per-case solver replay. This additive
source integration still requires native baseline and candidate testing.

## Limitations

The existing M2.4 implementation includes numerical EPS and boundary
guards; this exact mathematical extension deliberately has no EPS
rounding and does not replace that interface. Its proof is of root counts,
not universal local or global stability. An ascending interior root has
T_x>1, while a descending root merely has T_x<1; crossing -1 can still
destabilize it, as the preserved M2.4 negative example demonstrates.
A tangent is not classified by nonlinear stability. No endogenous capacity
choice, budget-balance, general buyer distribution, strategic policy
recommendation, empirical validation, originality or publication claim
is made. The earlier fixed-capacity analysis in M2.2/M2.3 and synthetic
M8.6 structural-recovery failures remain unchanged.
