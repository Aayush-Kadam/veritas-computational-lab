# M0 — Baseline signaling

**FACT.** Types are private, evidence is public, and the buyer purchases exactly
when posterior expected utility is nonnegative. The solution concept is PBE.

Timing: Nature draws `H` with probability `pi`; the seller observes type and
chooses `e`; the buyer observes `e`, updates by Bayes on path, and buys or rejects.
Seller payoff is `aR-c_theta e`; buyer payoff is `a[g]` for H and `a[-loss]` for L.

**DERIVATION. Proposition M0.1.** A separating PBE with H displaying and L not
displaying exists when `R>=c_H` and `c_L>=R`, supported by belief one after
display and zero after no display. H participation and L non-imitation are the
two inequalities. The cost difference alone is not sufficient because the
outside action has zero cost and no sale.

**Proposition M0.2.** If `c_L<R`, this separating candidate fails: L strictly
prefers a sale net of imitation cost.

**Proposition M0.3.** In an uninformative pooling outcome, trade survives iff
`pi >= loss/(g+loss)`. Thus signal collapse need not imply market collapse.

Pooling on display is sequentially rational when prior trade is profitable and
both types prefer the pooling sale after costs; pooling on no display can be
supported by pessimistic off-path beliefs when prior trade is profitable.
Semi-separating equilibria require buyer or low-type indifference and are
knife-edge in M0. Refinements are not imposed, so PBE multiplicity is reported.

**LIMITATION.** Off-path beliefs do substantial work; M1 adds verification.
