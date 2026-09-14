# M2 — Verification congestion

Evidence mass is `M(x)=pi+(1-pi)x`. We compare a hard cap
`q=min(1,A/M)` and smooth congestion `q=A/(A+lambda M)`, nested in a general
decreasing `q(M)`. A counterfeiter earns `(1-q)R-qF-c`.

**Proposition M2.1 (strategic complementarity).** For differentiable `q'<0`,
the derivative of counterfeit payoff with respect to aggregate fakery is
`-(R+F)q'(M)(1-pi)>0`. Fakery decisions are strategic complements.

**Proposition M2.2 (hard-cap threshold).** In the congested branch, pure `x=0`
is sustainable if `(1-A/pi)R-(A/pi)F-c<=0`; pure `x=1` is sustainable if
`(1-A)R-AF-c>=0`. Both can coexist over an interval. These are boundary
equilibria, not an interior S-curve.

**Trust.** Unverified evidence is accepted iff
`x<=x_T=pi*g/[(1-pi)loss]`, capped at one.

**NUMERICAL RESULT.** To model heterogeneous entry costs, we use the explicitly
reduced-form logit participation response `x=L(beta U_F(x))`. Fixed points and
local adaptive stability (`|T'(x)|<1`) are computed, not declared as theorems.
For sufficiently sharp response and congestion, one or three fixed points may
occur; continuation can display folds and hysteresis.

**Verification externality.** Under smooth congestion, an additional marginal
unit of aggregate low-type participation lowers every other claimant's audit
probability. The code reports the associated payoff spillover; a fee equal to the
marginal harm is the Pigouvian benchmark.

**CHECKPOINT — CONDITIONAL-GO.** There is economics beyond classical signaling:
the capacity externality couples agents' imitation decisions. But congestion is
not novel by itself and robust three-interior-equilibrium tipping requires the
heterogeneous-entry response. Claims are narrowed accordingly.
