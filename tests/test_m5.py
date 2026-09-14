from veritas.m5_reputation import *

def test_reset_weakens_reputation(): assert reputational_punishment(1,.8,.9)<reputational_punishment(1,.8,.1)
def test_reputation_can_separate(): assert separation_with_reputation(1,.2,0,0,.9,0)
