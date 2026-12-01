"""Evaluator/data generator only. Never imported by learner classes."""
import numpy as np
from .identification import vec,mat

def rng(seed,role,index=0):return np.random.default_rng(np.random.SeedSequence([seed,role,index]))
def ball(r,k,radius):
    v=r.normal(size=k);return radius*r.random()**(1/k)*v/np.linalg.norm(v)
def family(seed,index,cfg):
    r=rng(seed,0);n=cfg['n'];m=cfg['m'];d=n*(n+m)
    G=r.normal(size=(n,n));A=.6*G/max(np.linalg.norm(G,2),1e-12)
    base=vec(np.column_stack([A,r.normal(size=(n,m))/np.sqrt(n)]))
    U=np.linalg.qr(r.normal(size=(d,2)))[0]
    source=[mat(base+U@ball(r,2,.15),n) for _ in range(6)]
    target=[]
    for j in range(4):
        delta=U@ball(r,2,.15)
        if index==3 and j in cfg['suite4_unrelated_target_ids']:
            delta=ball(r,d,.30)
        elif cfg['residuals'][index]:
            e=r.normal(size=d);e-=U@(U.T@e);delta+=cfg['residuals'][index]*e/np.linalg.norm(e)
        target.append(mat(base+delta,n))
    assert max(np.linalg.norm(M[:,:n],2) for M in source+target)<=.9+1e-12
    return base,U,source,target

def tape(M,seed,role,index,T,segment=10,noise=.01):
    r=rng(seed,role,index);n,p=M.shape;m=p-n;Z=[];Y=[]
    for t in range(T):
        if t%segment==0:x=r.normal(size=n)
        u=r.uniform(-1,1,size=m);z=np.r_[x,u];y=M@z+np.sqrt(noise)*r.normal(size=n)
        Z.append(z);Y.append(y);x=y
    return np.array(Z),np.array(Y)
