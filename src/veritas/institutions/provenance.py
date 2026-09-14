def effective_verification(k, rho, cost_reduction=0.0, accuracy_gain=0.0):
    return max(0.0,k-cost_reduction), min(1.0,rho+accuracy_gain)
