def evidence_mass_competition(pi,x,N): return N*(pi+(1-pi)*x)


def audit_probability_competition(pi,x,N,A):
    return min(1.0,A/evidence_mass_competition(pi,x,N))


def seller_rent(R,N,concentration_rent=0.0): return R/N+concentration_rent
