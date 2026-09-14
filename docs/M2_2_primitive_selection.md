# M2.2 — Primitive selection

## Preserved impossibility

The M2.1 Demand-Discipline Impossibility is permanent: with one rational buyer threshold, purchase-contingent seller returns, and `c>0`, no PBE can sustain `x>x_T`. Rejection makes demand and the return to deception zero.

## Model A: rational heterogeneous buyers

Buyer `j` purchases iff posterior quality `mu` exceeds a private threshold `z_j`. For `z~G`, aggregate demand is `D(mu)=G(mu)`. Thresholds are structural: with buyer-specific good-state gain `g_j` and bad-state loss `ell_j`, `z_j=ell_j/(g_j+ell_j)`. No buyer misperceives the posterior.

With `M=pi+(1-pi)x`,

`mu(x)=pi/M`, and `mu_x=-pi(1-pi)/M^2<0`.

Therefore `D_x=g(mu)mu_x<0`. A deceptive seller with return `R_i~F` earns

`U_i=[1-q(x;A)]R_iG(mu(x))-c`.

Define `H(x)=[1-q]G(mu)`. The cutoff and entry map are

`r=c/H`, and `T_A=1-F(r)`.

### Proposition M2.2.A1 — Congestion versus Bayesian discipline

Under differentiability,

`H_x=(-q_x)G(mu)-(1-q)g(mu)(-mu_x)`.

The first term is the verification-congestion force; the second is Bayesian demand discipline. Moreover,

`T_Ax=f(c/H)cH_x/H^2`.

Thus seller entry is strategically complementary exactly where

`(-q_x)G(mu)>(1-q)g(mu)(-mu_x)`

provided the seller density at the cutoff is positive. This is an if-and-only-if sign result, not a multiplicity claim.

Equivalently,

`[-q_x/(1-q)] > [g(mu)/G(mu)](-mu_x)`.

The percentage growth of non-audit probability must exceed the reverse-hazard-weighted loss of buyer demand.

### Existence, uniqueness, and multiplicity

Continuity gives existence because `T_A` maps `[0,1]` into itself. `sup|T_Ax|<1` is sufficient for uniqueness. Alternating signs of `T_A-x` at four ordered points are sufficient for three equilibria; a local slope above one alone is not.

Uniform buyer thresholds imply `G(mu)=mu`. Under rational congestion,

`H=lambda*pi/(A+lambda*M)`,

which is strictly decreasing in `x`; congestion never dominates. This benchmark has no positive entry complementarity.

The bounded screen found genuine three-root equilibria under `Beta(2,5)` buyer thresholds for both tested seller distributions and both audit technologies. Verified rational-audit folds with lognormal sellers and `A=.8` occur at `(x,c)=(.081260,.407675)` and `(.234517,.414445)`. Aggregate demand at the folds is `.999465` and `.976583`. The equilibrium discontinuity is genuine, but the associated trust change is modest. It should not yet be called trust collapse.

### Why M2.1 fails to apply

For any continuous threshold distribution with support reaching zero, `G(mu)>0` whenever `mu>0`. Rational demand declines smoothly rather than becoming identically zero at one representative threshold. A positive transaction return can therefore remain, breaking the zero-demand step in the M2.1 contradiction. This does not guarantee complementarity; it merely makes it possible.

## Model B: non-purchase seller benefit

The minimal payoff is

`U_i=[1-q]R_iG(mu)+b-c`.

When immediate demand vanishes, positive deception persists iff `b>=c` (or for the fraction of heterogeneous sellers with `b_i>=c`). This breaks M2.1 because seller payoff no longer requires purchase.

As a primitive-selection model, this is too weak. If `b` is future sales, it belongs in a dynamic demand model. If it is ranking or visibility, its value must be derived from subsequent attention and transactions. If it is competitor harm, competition must be modeled. Taking `b` as exogenous guarantees a deception floor rather than generating new information economics. Multiplicity continues to come from standard enforcement congestion.

## Selection

Model A dominates because Bayesian credibility is essential, all agents remain rational, and the congestion-versus-discipline decomposition creates a sharp empirical and theoretical object. Model B is rejected at the primitive stage.
