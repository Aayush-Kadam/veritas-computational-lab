def certification_welfare(pi, g, loss, fee, accuracy, admin_cost=0.0):
    correct_good = pi*accuracy*g
    false_bad = (1-pi)*(1-accuracy)*loss
    return correct_good-false_bad-fee-admin_cost
