# M2.3: multiplicity versus Bayesian demand discipline

## Model and identities

Let `x` be deceptive entry, `mu(x)=pi/[pi+(1-pi)x]`, rational demand
`D(x)=G(mu(x))`, successful non-audit probability `s(x)=1-q(x)`, and
`H(x)=s(x)D(x)`. A seller with private return `R~F` enters when
`R H(x)>=c`, so `T(x)=1-F(c/H(x))` and equilibrium is `x=T(x)`.

Define the semi-elasticities

`C=s'/s=(-q_x)/(1-q)` and `B=-D'/D=[g(mu)/G(mu)](-mu_x)`.

Then

`H'/H=C-B`.

For `x>0`, define `E_C=xC`, `E_B=xB`,
`E_G=mu g(mu)/G(mu)`, and `E_mu=-x mu_x/mu`. Direct differentiation gives

`mu_x=-pi(1-pi)/[pi+(1-pi)x]^2`,

`E_mu=(1-pi)x/[pi+(1-pi)x]=1-mu`,

and therefore `E_B=E_G E_mu`. Hence `0<=E_mu<=1-pi`; it rises in `x`,
falls in `pi`, and posterior credibility alone cannot have elasticity above
`1-pi` on the unit interval.

## Theorem A: local amplification tradeoff

Assume differentiable `F,G,q`, positive `H,D,s`, and an interior equilibrium.
Let the seller participation elasticity (the cutoff times the hazard of the
upper tail) be

`E_F(r)=r f(r)/[1-F(r)]`, where `r=c/H`.

Then

`T'(x)=E_F(r)[E_C(x)-E_B(x)]`.

Proof. `r'/r=-H'/H`; hence `T'= -f(r)r'=rf(r)H'/H`. At equilibrium
`1-F(r)=x`, so `rf(r)=xE_F(r)`. Since `H'/H=(E_C-E_B)/x`, the result follows.

Thus a fold with `T'>1` requires both `E_C>E_B` and
`E_F(E_C-E_B)>1`. Holding the seller margin and congestion response fixed,
primitive changes that raise `B` locally while leaving the equilibrium point
and other local objects fixed lower the map slope one-for-one in `E_F x B`.
This is a local comparative statement, not a claim that arbitrary shifts of
`G` leave all equilibrium objects fixed.

## Theorem B: Bayesian-discipline uniqueness

Suppose `F` is a proper CDF, `H` is positive and continuous, and `B(x)>=C(x)`
throughout `(0,1)`. Then `H` is non-increasing, `c/H` is non-decreasing, and
`T` is non-increasing. Consequently `T(x)-x` is strictly decreasing and has at
most one zero. With the usual endpoint crossing, the equilibrium is unique.

This is stronger than a contraction condition: sufficiently strong rational
withdrawal reverses the strategic complementarity itself.

## Theorem C: equilibrium-pair demand-loss bound

Let `0<=x_L<x_H<=1` be two equilibria with positive `s,D,H`, common positive
cost `c`, and strictly increasing `F` on the relevant seller cutoffs. Then

`ln[D(x_L)/D(x_H)] < ln[s(x_H)/s(x_L)]`.

Proof. At equilibrium, `x=1-F(c/H)`. Since `x_H>x_L` and `F` is strictly
increasing, `c/H_H<c/H_L`, so `H_H>H_L`. Substituting `H=sD` and rearranging
gives `D_L/D_H<s_H/s_L` and the log inequality. Equivalently,
`1-D_H/D_L < 1-s_L/s_H`.

Unlike an interval argument, this result does not require `H` to be increasing
at every point between the equilibria. It applies directly to any ordered pair
of interior equilibria. Equality is approached only as seller-cutoff movement
vanishes. If `s_L=0`, the logarithmic expression is an uninformative infinite
bound; hard-cap boundary cases therefore do not establish economically sharp
discipline.

## Closed-form benchmark and distribution shape

With uniform buyers, `D=mu`, so `E_G=1` and `E_B=1-mu`. Under rational
congestion `q=A/(A+M)`, where `M=pi+(1-pi)x`,
`s=M/(A+M)` and `E_C=A(1-pi)x/[M(A+M)]`. Thus `E_C<E_B` for every `A,M>0`,
so `H` is decreasing and Theorem B gives uniqueness. This benchmark makes the
tradeoff transparent rather than relying on a numerical search.

For general buyers, multiplicity is favored when `G(mu)` is high but its local
reverse-hazard object `g(mu)/G(mu)` is low. That is the precise content behind
“tolerant buyers”: a large purchasing base with little mass at the current
posterior. Moving mass toward the current cutoff raises `E_G`, strengthens
withdrawal, and suppresses the fold. A large seller upper-tail hazard `E_F` can
amplify a small positive net feedback, but doing so through near-degenerate
seller returns is economically fragile and is flagged in computation.

## Scope

The results concern rational Bayesian demand under fixed verification capacity.
They do not say large demand losses are logically impossible. They say any two
ordered equilibria require the audit-survival gain to exceed the demand loss,
and that stronger demand responsiveness directly erodes the local feedback that
creates multiplicity. Endogenous capacity, prices, or dynamic learning would be
new models rather than exceptions to these statements.
