from .institutions import minimum_fine, certification_welfare, separating_warranty


def rank_institutions(pi,g,loss,R,c,d,k,cert_fee=0.15,cert_accuracy=0.95):
    liability_cost = d*minimum_fine(R,c,d) if d > 0 else float("inf")
    scores = {
        "liability": pi*g-liability_cost,
        "verification": pi*g-k,
        "certification": certification_welfare(pi,g,loss,cert_fee,cert_accuracy),
        "warranty": pi*g-separating_warranty(R,c),
    }
    return max(scores, key=scores.get), scores
