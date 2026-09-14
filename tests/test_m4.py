import math
from veritas.institutions import *
from veritas.m4_institutions import rank_institutions

def test_fine(): assert minimum_fine(1,.4,.5)==1.2
def test_no_enforcement(): assert math.isinf(minimum_fine(1,.4,0))
def test_warranty(): assert separating_warranty(1,.4)==.6
def test_ranking_returns_scores(): assert len(rank_institutions(.4,2,2,1,.4,.5,.3)[1])==4
