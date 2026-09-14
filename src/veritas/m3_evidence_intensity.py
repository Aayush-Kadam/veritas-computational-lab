"""M3 reduced-form continuous evidence experiment with measurable information."""
import math


def binary_entropy(p):
    if p in (0,1): return 0.0
    return -p*math.log(p,2)-(1-p)*math.log(1-p,2)


def equilibrium_evidence(R, a_h, a_l, alpha, c):
    """Cost-minimizing deterrence benchmark: e_H solves c*a_L*e^alpha=R."""
    e_h = (R/(c*a_l))**(1/alpha)
    return {"e_H": e_h, "e_L": 0.0, "volume": e_h}


def binary_mutual_information(pi, true_positive, false_positive):
    pe = pi*true_positive + (1-pi)*false_positive
    h_e = binary_entropy(pe)
    h_cond = pi*binary_entropy(true_positive)+(1-pi)*binary_entropy(false_positive)
    return h_e-h_cond


def inflation_metrics(pi, c, R=1, a_l=1, alpha=2):
    e = equilibrium_evidence(R,1,a_l,alpha,c)["volume"]
    fp = min(1.0, 0.15/max(c,1e-9))
    return {"volume": e, "mutual_information": binary_mutual_information(pi,1.0,fp)}
