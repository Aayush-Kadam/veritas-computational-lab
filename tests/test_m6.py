from veritas.m6_competition import *

def test_more_sellers_congest(): assert audit_probability_competition(.4,.5,5,.2)<audit_probability_competition(.4,.5,2,.2)
def test_rent_compression(): assert seller_rent(1,4)<seller_rent(1,2)
