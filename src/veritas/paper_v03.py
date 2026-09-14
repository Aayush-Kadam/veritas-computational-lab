"""PAPER-0.3 identification identities and explicit sharpness construction."""
from math import exp, log


def recover_from_cost_elasticities(epsilon_xc, epsilon_Dc, epsilon_sc):
    """Recover local VERITAS forces when the elasticity of cost is observed."""
    if epsilon_xc == 0:
        raise ValueError("epsilon_xc must be nonzero")
    denominator = 1 - (epsilon_Dc + epsilon_sc)
    if denominator == 0:
        raise ValueError("responses imply a singular feedback factor")
    delta = 1 / denominator
    return {
        "E_B": -epsilon_Dc / epsilon_xc,
        "E_C": epsilon_sc / epsilon_xc,
        "E_F": -epsilon_xc * delta,
        "Delta": delta,
        "feedback_factor": denominator,
    }


def recover_from_pure_shifter(beta_x, beta_D, beta_s):
    """Recover demand and congestion forces; the unknown cost first stage cancels."""
    if beta_x == 0:
        raise ValueError("beta_x must be nonzero")
    return {"E_B": -beta_D / beta_x, "E_C": beta_s / beta_x}


def sharpness_primitives(eta):
    """Parameters for an explicit stable, interior sharpness family.

    Buyers are uniform, pi=1/2, x_L=1/4 and x_H=1/2.  Audit survival is
    v(x)/(1+v(x)), with log v affine.  Seller-return quantiles are joined by
    monotone Hermite pieces whose endpoint density can be chosen arbitrarily
    small and positive, ensuring local stability.
    """
    if eta <= 0:
        raise ValueError("eta must be positive")
    delta = min(eta / 2, 0.01)
    x_L, x_H = 0.25, 0.5
    D_L, D_H = 1 / (1 + x_L), 1 / (1 + x_H)
    s_L = 0.4
    s_H = s_L * (D_L / D_H) * exp(delta)
    v_L, v_H = s_L / (1 - s_L), s_H / (1 - s_H)
    k = log(v_H / v_L) / (x_H - x_L)
    H_L, H_H = s_L * D_L, s_H * D_H
    c = 1.0
    r_L, r_H = c / H_L, c / H_H
    return dict(delta=delta, x_L=x_L, x_H=x_H, D_L=D_L, D_H=D_H,
                s_L=s_L, s_H=s_H, v_L=v_L, v_H=v_H, k=k, c=c,
                r_L=r_L, r_H=r_H, slack=log(r_L / r_H))
