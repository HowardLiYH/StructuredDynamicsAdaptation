import unittest,pickle,copy
import numpy as np
from numpy.testing import assert_allclose as eq
from sda.identification import *
from sda.lqr import solve,cost,bellman_gap
from sda.memory import inventory
from sda.systems import family,tape
import json,pathlib
from sda.numeric import eye

class NumericalTests(unittest.TestCase):
    def setUp(self):self.r=np.random.default_rng(310001)
    def test_identity_allocation_regression(self):
        import tracemalloc,gc
        eq(eye(6),np.eye(6),rtol=0,atol=0)
        gc.collect();tracemalloc.start()
        for i in range(3000):a=eye(4)
        del a;gc.collect();current,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
        self.assertLess(peak,1000000)
    def test_vectorization(self):
        M=self.r.normal(size=(3,5));z=self.r.normal(size=5);eq(design(z,3)@vec(M),M@z,atol=1e-12)
    def test_full_stats_batch_rls_and_checkpoint(self):
        Z=self.r.normal(size=(60,6));Y=self.r.normal(size=(60,4));prior=self.r.normal(size=(4,6))
        s=FullStats(4,6,prior)
        for z,y in zip(Z[:30],Y[:30]):s.update(z,y)
        restored=pickle.loads(pickle.dumps(s))
        for z,y in zip(Z[30:],Y[30:]):s.update(z,y);restored.update(z,y)
        eq(s.model(),restored.model(),rtol=0,atol=0)
        eq(s.model(),batch_full(Z,Y,prior=prior),rtol=1e-9,atol=1e-10)
        eq(s.model(),rls_full(Z,Y,prior=prior),rtol=1e-9,atol=1e-10)
    def test_coeff_stats_batch_rls_error_identity(self):
        n=3;d=15;k=2;Z=self.r.normal(size=(40,5));U=np.linalg.qr(self.r.normal(size=(d,k)))[0]
        base=self.r.normal(size=d);c=self.r.normal(size=k);e=self.r.normal(size=d)*.01
        D=np.vstack([design(z,n) for z in Z]);F=D@U;w=self.r.normal(size=len(D))*.02
        y=D@(base+U@c+e)+w;Y=y.reshape(-1,n);s=CoeffStats(base,U,n)
        for z,a in zip(Z,Y):s.update(z,a)
        expected=np.linalg.solve(F.T@F+.01*np.eye(k),F.T@(D@e+w)-.01*c)
        eq(s.coefficients()-c,expected,rtol=1e-9,atol=1e-10)
        eq(rls_coeff(Z,Y,base,U),s.coefficients(),rtol=1e-9,atol=1e-10)
        restored=pickle.loads(pickle.dumps(s));z=Z[0];a=Y[0];s.update(z,a);restored.update(z,a)
        eq(s.model(),restored.model(),rtol=0,atol=0)
    def test_exact_fit_and_singular_design(self):
        U=np.eye(6)[:,:2];base=np.zeros(6);c=np.array([2.,3.]);Z=np.eye(3);Y=np.array([mat(U@c,2)@z for z in Z])
        s=CoeffStats(base,U,2,0)
        for z,y in zip(Z,Y):s.update(z,y)
        eq(s.coefficients(),c,atol=1e-10)
        q=CoeffStats(base,U,2);q.update(np.zeros(3),np.ones(2));eq(q.coefficients(),0)
        self.assertEqual(q.excitation(),0.)
    def test_pca_and_joint_objective(self):
        n=2;d=6;U=np.linalg.qr(self.r.normal(size=(d,2)))[0];base=self.r.normal(size=d);tapes=[]
        for j in range(6):
            Z=self.r.normal(size=(40,3));M=mat(base+U@self.r.normal(size=2),n);tapes.append((Z,Z@M.T))
        b,V,s,_=fit_source_basis(tapes,2,0);eq(V@V.T,U@U.T,rtol=1e-9,atol=1e-10)
        V2,loss=fit_joint_basis(tapes,b,V,3);self.assertLess(max(loss),1e-20)
        noisy=[(Z,Y+self.r.normal(size=Y.shape)*.1) for Z,Y in tapes]
        _,loss=fit_joint_basis(noisy,b,V,3);self.assertTrue(np.all(np.diff(loss)<=1e-9))
    def test_transport_rotation_shift_and_bound(self):
        U=np.linalg.qr(self.r.normal(size=(8,3)))[0];T=np.linalg.qr(self.r.normal(size=(3,3)))[0]
        b=self.r.normal(size=8);c=self.r.normal(size=3);a=self.r.normal(size=3)
        _,h=transport(b,U,c,b+U@a,U@T);eq(h,0,atol=1e-12)
        V=np.linalg.qr(self.r.normal(size=(8,3)))[0];b1=self.r.normal(size=8)
        _,h=transport(b,U,c,b1,V);P=V@V.T
        eq(h,-(np.eye(8)-P)@(b-b1+U@c),atol=1e-12)
        sine=np.sqrt(max(0,1-np.linalg.svd(V.T@U,compute_uv=False)[-1]**2))
        eq(np.linalg.norm((np.eye(8)-P)@U,2),sine,atol=1e-12)
        self.assertLessEqual(np.linalg.norm(h),np.linalg.norm((np.eye(8)-P)@(b-b1))+sine*np.linalg.norm(c)+1e-12)
        self.assertGreater(np.linalg.norm(U@c-U@T@c),.01)
    def test_changed_span_stats_counterexample(self):
        # old basis e1 sees identical Gram/cross in both datasets; new e2 does not.
        b=np.zeros(2);U=np.array([[1.],[0.]]);V=np.array([[0.],[1.]])
        a=CoeffStats(b,U,1);c=CoeffStats(b,U,1)
        a.update(np.array([1.,0.]),np.array([1.]));c.update(np.array([1.,2.]),np.array([1.]))
        eq(a.g,c.g);eq(a.b,c.b)
        x=CoeffStats(b,V,1);y=CoeffStats(b,V,1)
        x.update(np.array([1.,0.]),np.array([1.]));y.update(np.array([1.,2.]),np.array([1.]))
        self.assertFalse(np.allclose(x.g,y.g))
        with self.assertRaises(ValueError):a.replace_basis(V)
    def test_same_span_stats_affine_transform(self):
        U=np.linalg.qr(self.r.normal(size=(6,2)))[0];T=np.linalg.qr(self.r.normal(size=(2,2)))[0]
        b=self.r.normal(size=6);a=self.r.normal(size=2);Z=self.r.normal(size=(30,3));Y=self.r.normal(size=(30,2))
        old=CoeffStats(b,U,2);new=CoeffStats(b+U@a,U@T,2)
        for z,y in zip(Z,Y):old.update(z,y);new.update(z,y)
        G=unpack(old.g,2);eq(unpack(new.g,2),T.T@G@T,rtol=1e-9,atol=1e-10)
        eq(new.b,T.T@(old.b-G@a),rtol=1e-9,atol=1e-10)
        # To preserve the OLD prior, new coordinates need shifted prior mean.
        c=np.linalg.solve(unpack(new.g,2)+.01*eye(2),new.b-.01*T.T@a)
        eq(a+T@c,old.coefficients(),rtol=1e-9,atol=1e-10)
    def test_accumulated_projection_loss_and_cost_linear_term(self):
        e1=np.array([[1.],[0.]]);e2=e1[::-1];b=np.zeros(2)
        c1,h1=transport(b,e1,np.ones(1),b,e2);c2,h2=transport(b,e2,c1,b,e1)
        eq(e1@c2,np.zeros(2));eq(h1+h2,np.array([-1.,0.]))
        f=lambda q:cost(np.array([[.8,1.]]),solve(np.array([[q,1.]]),eye(1),eye(1),1)[0],eye(1),eye(1),np.zeros((1,1)))
        derivative=(f(.4+1e-5)-f(.4-1e-5))/(2e-5)
        eq(derivative,-.4,rtol=1e-8,atol=1e-9)
    def test_lqr_hand_cost_bellman(self):
        M=np.array([[.8,1.]]);Q=R=np.eye(1);K,P=solve(M,Q,R,1)
        eq(K[0],[[ -.4 ]]);eq(P[0],[[1.32]])
        eq(cost(M,K,Q,R,np.array([[.1]])),1.42)
        M=np.array([[.6,.1,1.],[0.,.5,.2]]);Q=np.eye(2);R=np.eye(1);W=.01*Q
        K,P=solve(M,Q,R,10);other=K+.2;J=cost(M,other,Q,R,W);Jopt=cost(M,K,Q,R,W)
        eq(J-Jopt,bellman_gap(M,other,K,P,R,W),rtol=1e-9,atol=1e-10)
        eq(Jopt,np.trace(P[0])+sum(np.trace(P[t+1]@W) for t in range(10)),rtol=1e-9)
    def test_causality_split_and_inventory(self):
        cfg=json.loads(pathlib.Path('configs/development.json').read_text());b,U,src,tgt=family(310101,0,cfg)
        Z,Y=tape(tgt[0],310101,2,0,100);future=Y.copy();future[20:]+=999
        s=FullStats(4,6);s2=FullStats(4,6)
        for z,y,y2 in zip(Z[:20],Y[:20],future[:20]):s.update(z,y);s2.update(z,y2)
        self.assertEqual(pickle.dumps(s),pickle.dumps(s2))
        self.assertFalse(np.array_equal(tape(src[0],310101,1,0,100)[0],Z))
        q=CoeffStats(np.zeros(24),np.eye(24)[:,:2].copy(),4)
        self.assertEqual(inventory(q)['ndarray_bytes'],8*(24+48+3+2))
        self.assertEqual(inventory([q,q])['ndarray_bytes'],inventory(q)['ndarray_bytes'])

if __name__=='__main__':unittest.main(verbosity=2)
