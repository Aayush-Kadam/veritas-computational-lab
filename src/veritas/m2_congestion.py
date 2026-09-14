"""M2 capacity congestion and a transparent participation-response extension."""
import math
from .m1_verification import posterior
from .solvers.fixed_point import fixed_points
from .solvers.stability import locally_stable


def evidence_mass(pi, x): return pi + (1-pi)*x


def hard_cap_q(pi, x, A): return min(1.0, A/evidence_mass(pi, x))


def smooth_q(pi, x, A, lam=1.0): return A/(A + lam*evidence_mass(pi, x))


def fake_payoff(q, R, c, fine=0.0): return (1-q)*R - q*fine - c


def trust_threshold(pi, g, loss):
    return min(1.0, pi*g/((1-pi)*loss))


def trusted(pi, x, g, loss): return posterior(pi, x)*g-(1-posterior(pi, x))*loss >= 0


def logistic_response(payoff, precision=12.0):
    z = max(-700.0, min(700.0, precision*payoff))
    return 1/(1+math.exp(-z))


def response_map(pi, A, R, c, lam=1.0, fine=0.0, precision=12.0, technology="smooth"):
    qfun = hard_cap_q if technology == "hard" else lambda p,x,a: smooth_q(p,x,a,lam)
    return lambda x: logistic_response(fake_payoff(qfun(pi,x,A),R,c,fine), precision)


def equilibria(**kwargs):
    f = response_map(**kwargs)
    return [{"x": x, "stable": locally_stable(f,x), "q":
             (hard_cap_q(kwargs["pi"],x,kwargs["A"]) if kwargs.get("technology")=="hard" else
              smooth_q(kwargs["pi"],x,kwargs["A"],kwargs.get("lam",1.0)))} for x in fixed_points(f)]


def marginal_congestion_externality(pi, x, A, lam, R):
    """Loss imposed on other low types via lower q under smooth congestion."""
    M = evidence_mass(pi,x)
    minus_dq_dx = A*lam*(1-pi)/(A+lam*M)**2
    return (1-pi)*x*R*minus_dq_dx
