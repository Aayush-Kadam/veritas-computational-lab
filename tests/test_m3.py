from veritas.m3_evidence_intensity import *

def test_information_bounds(): assert 0<=binary_mutual_information(.5,1,.5)<=1
def test_cheaper_means_more_benchmark_evidence():
    assert inflation_metrics(.4,.2)["volume"]>inflation_metrics(.4,.8)["volume"]
