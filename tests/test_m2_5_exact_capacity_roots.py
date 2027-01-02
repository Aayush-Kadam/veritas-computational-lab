"""Independent analytic root-count oracle + frozen controls. Not executed at author freeze."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import unittest

from veritas import m2_5_exact_capacity_roots as sut

def sg(x):return (x>0)-(x<0)
def coeff(pi,A,k,c):
    b=1+k;K=c*c*(1-pi)*(1-pi)
    return (-K*A*A,4*pi-2*K*A*b,-8*pi-K*b*b,4*pi)
def R(A,k,m):return A*(1-3*m)-(1+k)*m*(1+m)
def oracle(pi,A,k,c):
    """Never imports candidate polynomial or Sturm routines."""
    b=1+k;C0=2*pi/(A+b*pi);corner=c>=C0
    if R(A,k,pi)<=0:return corner,int(c<C0),0
    if c<=C0:return corner,1,0
    # At unique positive critical m*, m^2=a-d*m, m^3=-da+(a+d^2)m.
    a=A/b;d=(3*A+b)/b;p0,p1,p2,p3=coeff(pi,A,k,c)
    u=p0+p2*a-p3*d*a;v=p1-p2*d+p3*(a+d*d)
    if v==0:s=sg(u)
    else:
        r=-u/v
        cmp=1 if r<=pi else -1 if r>=1 else sg(R(A,k,r))
        s=sg(v)*cmp
    return corner,2 if s>0 else 1 if s==0 else 0,int(s==0)

def sign_side(p,x,side):
    # Independent cubic Taylor coefficients, not candidate derivatives.
    p0,p1,p2,p3=p
    vals=(p0+p1*x+p2*x*x+p3*x*x*x,p1+2*p2*x+3*p3*x*x,p2+3*p3*x,p3)
    for order,a in enumerate(vals):
        if a:return sg(a)*side**order
    raise AssertionError("zero cubic")

class Tests(unittest.TestCase):
    def check(self,pi,A,k,c):
        z=sut.certify(pi,A,k,c);expected=oracle(pi,A,k,c)
        self.assertEqual(z.status,"CERTIFIED_RESTRICTED_EXACT_ROOTS")
        self.assertEqual((z.corner,z.distinct_interior,sum(x.multiplicity==2 for x in z.roots)),expected)
        self.assertEqual(len(z.roots),z.distinct_interior)
        p=coeff(pi,A,k,c)
        for root in z.roots:
            a,b=root.lo,root.hi
            if a==b:
                self.assertTrue(pi<a<1)
                self.assertEqual(sum(p[i]*a**i for i in range(4)),0)
                left,right=sign_side(p,a,-1),sign_side(p,b,1)
                dp=p[1]+2*p[2]*a+3*p[3]*a*a
                self.assertEqual(root.multiplicity==2,dp==0)
            else:
                self.assertTrue(pi<=a<b<=1)
                self.assertLessEqual(b-a,F(1,2**48))
                left,right=sign_side(p,a,1),sign_side(p,b,-1)
                # Validate one-root result with candidate's separate certificate checker.
                # Independent oracle on total count and independent signs remain separate.
                budget=sut.Budget(20000);sf,_=sut.sf(p,budget)
                self.assertEqual(sut.count_open(sut.sturm(sf,budget),a,b,budget),1)
            if root.multiplicity==2:
                self.assertEqual((left,right,root.branch),(-1,-1,"tangent"))
                if a==b:self.assertEqual(R(A,k,a),0)
                else:self.assertTrue(R(A,k,a)>0>R(A,k,b))
            else:
                self.assertEqual(left,-right)
                self.assertEqual(root.branch,"ascending" if left<right else "descending")
        for l,r in zip(z.roots,z.roots[1:]):
            self.assertLessEqual(l.hi,r.lo)
            self.assertFalse(l.singleton and r.singleton and l.hi==r.lo)
        return z
    def test_fixed_grid(self):
        counts=Counter();checks=0
        for pi,A,k,c in product((F(1,16),F(1,9),F(1,4),F(1,2),F(3,4)),
                  (F(1,32),F(1,8),F(10,27),F(1),F(4)),(F(0),F(1),F(3)),
                  (F(1,32),F(1,8),F(1,4),F(13,50),F(4,15),F(27,50),F(1))):
            z=self.check(pi,A,k,c);counts[z.corner,z.distinct_interior]+=1;checks+=z.checks
        self.assertEqual(sum(counts.values()),525)
        print("fixed 525 outcomes count classes/checks",dict(counts),checks)
    def test_exact_fold_and_near_pairs(self):
        pi,A,k=F(1,16),F(10,27),F(1)
        for c,n in ((F(1,4),(False,1)),(F(27,107),(True,1)),(F(13,50),(True,2)),
                    (F(4,15),(True,1)),(F(27,100),(True,0))):
            z=self.check(pi,A,k,c);self.assertEqual((z.corner,z.distinct_interior),n)
        z=self.check(pi,A,k,F(4,15));r=z.roots[0];m=F(1,9)
        self.assertEqual(r.multiplicity,2)
        self.assertTrue(r.lo==m==r.hi or r.lo<m<r.hi)
        eps=F(1,10**16)
        z=self.check(pi,A,k,F(4,15)-eps)
        self.assertEqual(z.distinct_interior,2);self.assertLess(z.roots[0].hi,z.roots[1].lo)
        self.assertEqual(self.check(pi,A,k,F(4,15)+eps).distinct_interior,0)
        self.assertEqual(self.check(pi,A,k,F(27,107)-eps).distinct_interior,1)
        self.assertEqual(self.check(pi,A,k,F(27,107)+eps).distinct_interior,2)
    def test_boundary_critical_and_midpoint(self):
        pi,A,k=F(1,9),F(10,27),F(1);c=F(3,8);eps=F(1,10**10)
        self.assertEqual(R(A,k,pi),0)
        for cost,expect in ((c-eps,(False,1)),(c,(True,0)),(c+eps,(True,0))):
            z=self.check(pi,A,k,cost);self.assertEqual((z.corner,z.distinct_interior),expect)
        z=self.check(F(1,49),F(1),F(1),F(5,99))
        self.assertEqual(sum(r.singleton and r.lo==F(25,49) for r in z.roots),1)
    def test_all_or_nothing_resource_hold(self):
        args=(F(1,16),F(10,27),F(1),F(13,50))
        for kw in ({"max_depth":1},{"max_calls":1}):
            z=sut.certify(*args,**kw)
            self.assertEqual((z.status,z.corner,z.distinct_interior,z.roots),("HOLD_RESOURCE_LIMIT",None,None,()))
        z=sut.certify(F(1,2**300),args[1],args[2],args[3])
        self.assertEqual((z.status,z.corner,z.distinct_interior,z.roots),("HOLD_RESOURCE_LIMIT",None,None,()))
    def test_domain(self):
        for args in ((.25,F(1),F(1),F(1)),(True,F(1),F(1),F(1)),(float("nan"),F(1),F(1),F(1)),
                     (0,1,1,1),(1,1,1,1),(F(1,2),0,1,1),(F(1,2),1,-1,1),(F(1,2),1,1,0)):
            with self.assertRaises(ValueError):sut.certify(*args)
        with self.assertRaises(ValueError):sut.certify(F(1,2),1,1,1,alpha=1)
        with self.assertRaises(ValueError):sut.certify(F(1,2),1,1,1,max_calls=True)
if __name__=="__main__":unittest.main(verbosity=2)
