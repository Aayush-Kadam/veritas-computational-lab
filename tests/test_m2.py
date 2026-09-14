import pytest
from veritas.m2_congestion import *

def test_hard_cap_bounds(): assert 0 < hard_cap_q(.4,.5,.2) < 1
def test_unlimited_capacity(): assert hard_cap_q(.4,1,2)==1
def test_congestion(): assert smooth_q(.4,.8,.2)<smooth_q(.4,.1,.2)
def test_trust_threshold(): assert trust_threshold(.4,2,2)==pytest.approx(2/3)
def test_externality_positive(): assert marginal_congestion_externality(.4,.5,.2,1,1)>0
def test_fixed_points_valid():
    es=equilibria(pi=.3,A=.12,R=1,c=.3,precision=20)
    assert es and all(0<=e["x"]<=1 for e in es)
