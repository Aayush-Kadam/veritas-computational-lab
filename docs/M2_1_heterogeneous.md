# M2.1 — Heterogeneous participation and Bayesian trust

## 1. Formal game

There is a unit mass of sellers. Quality is high with prior probability `pi` and low with probability `1-pi`. High-quality sellers display genuine evidence. Each low-quality seller privately observes a gross transaction return `R_i ~ F`, with continuous CDF `F` and density `f`, and chooses whether to fabricate at resource cost `c>0`. Total claim mass is

`M(x)=pi+(1-pi)x`,

where `x` is the fraction of low-quality sellers fabricating. A verifier with capacity `A` audits a claim with common probability `q(x;A)=Q(M(x),A)`. An audit reveals quality perfectly; an audited low-quality claim is rejected. After observing displayed evidence and whether it was cleared by an audit, a competitive buyer chooses whether to purchase an unaudited claim. A high-quality purchase yields buyer gain `g`; a low-quality purchase yields loss `ell`. Transfers to sellers are excluded from welfare.

Given buyer purchase probability `a`, a low-quality seller fabricates iff

`a[1-q(x;A)]R_i-c >= 0`.

When `a=1`, the participation threshold and latent entry map are

`r(x)=c/[1-q(x;A)]`,

`T(x;c,A)=1-F(r(x))`.

An entry equilibrium under maintained purchase solves `x=T(x)`. This extends homogeneous M2 by replacing a representative low type or logit response with an explicit private-return distribution.

The buyer posterior after unverified evidence is

`mu(x)=pi/[pi+(1-pi)x]`.

The buyer purchases iff `mu(x)g-[1-mu(x)]ell >= 0`, equivalently iff

`x <= x_T=min{1, pi*g/[(1-pi)ell]}`.

The equilibrium concept is a symmetric perfect Bayesian equilibrium in cutoff strategies for low sellers, with Bayes-consistent buyer beliefs and a capacity-feasible common audit probability.

## 2. Latent-map propositions

### Proposition M2.1.1 — Strategic complementarity (proved)

Assume `F` is differentiable at `r(x)`, `c>0`, `q<1`, and `q_x<0`. Then

`T_x(x)=-c f(r(x))q_x(x;A)/[1-q(x;A)]^2 >= 0`,

strictly when `f(r)>0`. Proof: differentiate `r=c/(1-q)` to obtain `r_x=c q_x/(1-q)^2<0`, then use `T_x=-f(r)r_x`. Higher participation lowers audit effectiveness, lowers the return cutoff, and attracts marginal sellers. Complementarity alone does not imply multiplicity.

At an interior equilibrium, this can be written as

`T_x = [(1-pi)x r f(r)/M] * epsilon_q`,

where `epsilon_q=-(M/q)Q_M * q/(1-q)` is the semi-elastic congestion amplification relevant for the non-audit probability. The feedback exceeds one only when participation mass near the cutoff and congestion sensitivity are jointly large.

### Proposition M2.1.2 — Existence (proved)

If `F` and `q` are continuous and `0<=q<1`, then `T:[0,1]->[0,1]` is continuous. Define `G=T-x`. Since `G(0)>=0` and `G(1)<=0`, the intermediate value theorem gives at least one fixed point. Boundary equilibria satisfy `T(0)=0` or `T(1)=1`; all others are interior.

### Proposition M2.1.3 — Sufficient uniqueness (proved)

If

`sup_x {-c f(r(x))q_x(x;A)/[1-q(x;A)]^2} < 1`,

then `T` is a contraction and has a unique fixed point. Weak congestion, low density at the participation margin, or low audit sensitivity is sufficient. High capacity is not unconditionally uniqueness-promoting for every technology because it also changes the cutoff; the displayed primitive bound is the correct statement.

### Theorem M2.1.A — Three latent fixed points (proved sufficient condition)

Let `G(x)=T(x)-x` be continuous. If there exist `0<=a<b<c<d<=1` such that

`G(a)>=0`, `G(b)<0`, `G(c)>0`, and `G(d)<=0`,

then there exist fixed points `x_L in (a,b)`, `x_M in (b,c)`, and `x_H in (c,d)`. If all crossings are transversal, their slopes alternate: `T_x(x_L)<1`, `T_x(x_M)>1`, and `T_x(x_H)<1`. This is an honest crossing theorem: `T_x>1` somewhere is neither necessary nor sufficient by itself.

### Proposition M2.1.4 — Local adaptive stability (proved)

Under the explicitly defined adjustment process `x_(t+1)=T(x_t)`, an interior fixed point is locally asymptotically stable if `|T_x(x*)|<1` and unstable if `|T_x(x*)|>1`. This is stability of the maintained-purchase adaptive map, not a claim about every learning process.

### Proposition M2.1.B — Fold conditions (proved locally)

For `H(x,z)=T(x;z)-x`, with scalar primitive `z` equal to `c` or `A`, a regular saddle-node occurs at `(x_dagger,z_dagger)` if

`H=0`, `H_x=0`, `H_xx != 0`, and `H_z != 0`.

The implicit-function theorem fails in the branch direction while the standard saddle-node normal form applies. Thus the equilibrium count changes by two locally. For `Lognormal(0,0.2)`, rational congestion, `pi=.3`, and `A=.4`, independent numerical solution gives folds `(x,c)=(.149344735,.618988320)` and `(.356799282,.622929205)`, with nonzero second and parameter derivatives. The latent hysteresis width is `.003940885`. This is only 0.63 percent of the central cost value and is fragile.

## 3. Closed-form uniform benchmark

For `R ~ Uniform[R_min,R_max]` and rational congestion `q=A/(A+lambda M)`, an unclipped interior equilibrium obeys

`(D x-B)[pi+(1-pi)x]+cA/lambda=0`,

where `D=R_max-R_min` and `B=R_max-c`. Hence

`D(1-pi)x^2 + [D pi-B(1-pi)]x -B pi+cA/lambda=0`.

Its discriminant and support restrictions catalogue admissible interior roots. Because the unclipped response is concave in `x`, this benchmark cannot generically deliver three interior roots; apparent third roots arise from support clipping or boundaries. This is a useful negative benchmark.

## 4. Bayesian consistency theorem

### Theorem M2.1.C — Rational buyer skepticism rules out low-trust entry equilibria (proved)

Assume `c>0`, audited low-quality claims are rejected, and a seller earns `R_i` only from a completed transaction. There is no perfect Bayesian equilibrium with `x>x_T`.

Proof. If `x>x_T`, Bayes' rule gives a posterior for which purchasing an unaudited claim has strictly negative expected payoff. Sequential rationality requires the buyer to reject. A low-quality fabricator is rejected whether audited or unaudited and earns `-c<0`, while non-fabrication yields zero. Hence all low-quality sellers strictly choose not to fabricate, implying `x=0`, a contradiction.

At `x=x_T` the buyer may mix. A trust-boundary equilibrium exists only if a purchase probability `a in [0,1]` makes `x_T=1-F(c/[a(1-q(x_T))])`. Such an equilibrium is knife-edge and is not locally stable under the discontinuous best-response adjustment. Therefore the stable high-fakery/low-trust branch in the latent map is not an equilibrium of the complete Bayesian model.

This theorem kills the proposed trust-tipping interpretation under the stated primitives. Restoring a low-trust branch requires an additional force—naive buyers, seller benefits not contingent on purchase, or buyer commitment—which is outside M2.1 and would change the economic model.

## 5. Externality and welfare

Bad-trade loss is `(1-pi)x(1-q)ell`. Holding buyer trade behavior fixed below `x_T`, one additional low-type entrant lowers the audit probability for existing deceivers. The congestion component of marginal harm per entrant is

`MEC_bad=x(-q_x)ell>0`.

If completed audits cost `k`, audit reallocation contributes `k M q_x/(1-pi)<=0`. Thus

`MEC=x(-q_x)ell+k M q_x/(1-pi)`

is positive when `x ell > k M/(1-pi)`. This is the precise sufficient condition; resource savings can offset the bad-trade externality otherwise. A fee `tau=MEC` internalizes this narrow margin locally. It weakly reduces entry when the cutoff response is monotone, but need not eliminate multiplicity or implement the full social optimum.

With seller receipts treated as transfers, low-quality fabrication is wasteful and undetected low-quality trade is harmful. In the baseline welfare function, `x_SO=0`; this conclusion is derived from the maintained assumptions, not imposed. The decentralized model can have `x_EQ>0`, so excessive deception follows. The result is economically valid but not novel: enforcement-congestion externalities and corrective capacity adjustment are direct prior art.

At `x_T`, buyer rejection also destroys good transactions if audited clearance is required, creating a discrete honest-seller/adverse-selection harm. It reinforces skepticism but does not restore the rejected low-trust equilibrium.
