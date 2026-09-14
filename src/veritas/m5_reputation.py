def reputational_punishment(R, delta, reset):
    """Present value lost after detection, with survival probability 1-reset."""
    z = delta*(1-reset)
    return 0.0 if z == 0 else z*R/(1-z)


def separation_with_reputation(R,c,d,F,delta,reset):
    return c+d*F+reputational_punishment(R,delta,reset) >= R
