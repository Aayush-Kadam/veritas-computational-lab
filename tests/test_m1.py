import pytest
from veritas.m1_verification import *

def test_bayes(): assert posterior(.4,.5)==pytest.approx(.4/.7)
def test_mixed_indifference():
    z=mixed_equilibrium(.4,2,1,.4,.3)
    assert z and (1-z["y"])*1-.4==pytest.approx(0)
    assert (1-z["mu"])*2==pytest.approx(.3)
def test_boundary_not_interior(): assert mixed_equilibrium(.4,2,1,1,.3) is None
def test_imperfect(): assert imperfect_detection_verification(1,.4,.5)==1
