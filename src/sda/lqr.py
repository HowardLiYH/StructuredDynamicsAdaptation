import numpy as np
from .numeric import eye

def solve(M,Q,R,H=30,Qf=None):
    n=len(Q);A=M[:,:n];B=M[:,n:];P=Q.copy() if Qf is None else Qf.copy()
    Ks=[];Ps=[P]
    for t in range(H):
        K=-np.linalg.solve(R+B.T@P@B,B.T@P@A)
        F=A+B@K;P=Q+K.T@R@K+F.T@P@F;P=(P+P.T)/2
        Ks.append(K);Ps.append(P)
    return np.array(Ks[::-1]),np.array(Ps[::-1])

def cost(M,Ks,Q,R,W,X0=None,Qf=None):
    n=len(Q);A=M[:,:n];B=M[:,n:];X=eye(n) if X0 is None else X0.copy();J=0.
    for K in Ks:
        J+=np.trace((Q+K.T@R@K)@X);F=A+B@K;X=F@X@F.T+W
    return float(J+np.trace((Q if Qf is None else Qf)@X))

def bellman_gap(M,Ks,Kopt,Ps,R,W,X0=None):
    n=M.shape[0];A=M[:,:n];B=M[:,n:];X=eye(n) if X0 is None else X0.copy();gap=0.
    for t,K in enumerate(Ks):
        d=K-Kopt[t];S=R+B.T@Ps[t+1]@B
        gap+=np.trace(d.T@S@d@X);F=A+B@K;X=F@X@F.T+W
    return float(gap)
