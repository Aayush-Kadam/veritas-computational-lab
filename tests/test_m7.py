import math
from veritas.metrics.trust_price_index import trust_price_index
from veritas.analysis.sensitivity import monte_carlo

def test_tpi_zero_at_prior(): assert trust_price_index(.6,.5,.3)==0
def test_tpi_positive(): assert trust_price_index(.4,.8,.3)>0
def test_tpi_infeasible(): assert math.isinf(trust_price_index(.4,.8,.3,.3))
def test_reproducible(): assert monte_carlo(3,7)==monte_carlo(3,7)
