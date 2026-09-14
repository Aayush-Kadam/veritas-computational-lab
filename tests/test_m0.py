import pytest
from veritas.m0_baseline import *

def test_threshold(): assert trade_threshold(2,2)==.5
def test_separation_boundary(): assert separation_condition(1,1,0)
def test_high_cost_participation(): assert not separation_condition(1,2,1.1)
def test_signal_not_market_collapse():
    r=classify(.8,2,2,1,.5)
    assert r.signal_collapse and not r.market_collapse
def test_market_collapse(): assert classify(.2,2,2,1,.5).market_collapse
