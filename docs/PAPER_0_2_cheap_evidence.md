# PAPER-0.2: cheap-evidence comparative statics

Let `x=T(x,c,A)`, `H=sD`, `r=c/H`, and define

- `E_F=rf(r)/[1-F(r)]`;
- `E_C=x s_x/s`;
- `E_B=-x D_x/D`;
- `Delta=1-E_F(E_C-E_B)=1-T_x`.

## Fabrication-cost theorem

At a regular interior equilibrium,

`dx/dc = -x E_F/(c Delta)`

and

`epsilon_xc = -E_F/Delta`.

At a dynamically stable equilibrium under adaptive entry,
`|T_x|<1`, hence `Delta>0`: raising fabrication cost reduces deception and
cheapening evidence increases it. In a complementarity region `E_C>E_B`, the
feedback factor `1/Delta` exceeds one and magnifies the direct seller-entry
response. Demand discipline raises the denominator holding other local objects
fixed and attenuates the response.

The induced responses are

`epsilon_Dc = E_B E_F/Delta`

and

`epsilon_sc = -E_C E_F/Delta`.

Consequently cheaper evidence lowers rational demand and raises deception
survival. If `E_C>0`,

`epsilon_Dc/(-epsilon_sc)=E_B/E_C`.

In a complementarity region, `E_B/E_C<1`; the absolute percentage response of
demand is smaller than that of deception survival. This integrates along any
regular connected branch segment on which complementarity persists. It is a
cross-cost result, not the proof of PAPER-0.1's same-cost equilibrium-pair bound.

## Near-fold proposition

Along stable equilibria with `T_x -> 1-`, the feedback factor diverges. If
`E_F` stays positive and finite, `|epsilon_xc|` diverges. Demand and survival
responses diverge when their respective elasticities remain positive, while
their ratio remains `E_B/E_C`. This is local fragility; the derivative is
undefined at the fold and does not by itself imply a discrete equilibrium jump
or a large cross-branch demand loss.

## Verification-capacity response

Define `E_A=-A s_A/s=A q_A/s>0`. At a stable interior equilibrium,

`epsilon_xA = -E_F E_A/Delta`,

`epsilon_DA = -E_B epsilon_xA`,

and

`epsilon_sA = -E_A(1+E_F E_B)/Delta`.

Thus higher verification capacity reduces deception and raises demand through
the same equilibrium feedback architecture.

## Limits

If `H` is bounded away from zero and `F(0)=0`, equilibrium entry converges to one
as `c` approaches zero. Rational discipline does not prevent full deception when
fabrication is literally free and a positive commercial opportunity remains. If
seller returns are bounded above, sufficiently high cost produces unique zero
entry; with unbounded returns, entry approaches zero only asymptotically.
