import numpy as np
from .numeric import eye

def vec(M): return np.asarray(M).reshape(-1, order='F')
def mat(v,n): return np.asarray(v).reshape(n,-1,order='F')
def design(z,n): return np.kron(np.asarray(z).reshape(1,-1),eye(n))
def packed(M): return M[np.triu_indices(len(M))].copy()
def unpack(v,k):
    M=np.zeros((k,k)); ix=np.triu_indices(k); M[ix]=v; M[(ix[1],ix[0])]=v
    return M

class FullStats:
    """Exact unregularized packed Gram and cross-statistics; prior supplied once."""
    def __init__(self,n,p,prior=None,beta=.01):
        self.n=n;self.p=p;self.beta=float(beta);self.count=0
        self.prior=None if prior is None else np.asarray(prior)
        self.g=np.zeros(p*(p+1)//2);self.s=np.zeros((n,p))
    def update(self,z,y):
        self.g+=packed(np.outer(z,z)); self.s+=np.outer(y,z);self.count+=1
    def model(self):
        G=unpack(self.g,self.p)+self.beta*eye(self.p)
        rhs=self.s if self.prior is None else self.s+self.beta*self.prior
        return np.linalg.solve(G,rhs.T).T
    def excitation(self):return np.sqrt(max(0.,np.linalg.eigvalsh(unpack(self.g,self.p))[0]))

class CoeffStats:
    """Fixed-base/basis exact quadratic data statistics, no retained target tape."""
    def __init__(self,base,U,n,beta=.01):
        self.base=np.asarray(base);self.U=np.asarray(U)
        self.n=n;self.k=U.shape[1];self.beta=float(beta);self.count=0
        self.g=np.zeros(self.k*(self.k+1)//2);self.b=np.zeros(self.k)
    def update(self,z,y):
        D=design(z,self.n);F=D@self.U;v=y-D@self.base
        self.g+=packed(F.T@F);self.b+=F.T@v;self.count+=1
    def coefficients(self):
        G=unpack(self.g,self.k)
        if self.beta==0:return np.linalg.lstsq(G,self.b,rcond=1e-12)[0]
        return np.linalg.solve(G+self.beta*eye(self.k),self.b)
    def model(self):return mat(self.base+self.U@self.coefficients(),self.n)
    def excitation(self):return np.sqrt(max(0.,np.linalg.eigvalsh(unpack(self.g,self.k))[0]))
    def replace_basis(self,*args):
        raise ValueError('Fixed basis statistics cannot be reused for a changed span')

def batch_full(Z,Y,beta=.01,prior=None):
    rhs=Y.T@Z
    if prior is not None:rhs+=beta*prior
    return np.linalg.solve(Z.T@Z+beta*eye(Z.shape[1]),rhs.T).T

def rls_full(Z,Y,beta=.01,prior=None):
    M=np.zeros((Y.shape[1],Z.shape[1])) if prior is None else prior.copy()
    P=eye(Z.shape[1])/beta
    for z,y in zip(Z,Y):
        a=P@z;gain=a/(1+z@a);M+=np.outer(y-M@z,gain);P-=np.outer(gain,a)
    return M

def rls_coeff(Z,Y,base,U,beta=.01):
    c=np.zeros(U.shape[1]);P=eye(len(c))/beta
    for z,y in zip(Z,Y):
        D=design(z,Y.shape[1]);F=D@U;v=y-D@base
        # Sequential scalar observations are exactly block RLS at fixed basis.
        for f,a in zip(F,v):
            q=P@f;gain=q/(1+f@q);c+=gain*(a-f@c);P-=np.outer(gain,q)
    return c

def fit_source_basis(tapes,k,beta=.01):
    models=np.column_stack([vec(batch_full(Z,Y,beta)) for Z,Y in tapes])
    base=models.mean(axis=1);U,s,_=np.linalg.svd(models-base[:,None],full_matrices=False)
    # deterministic signs; reconstructed subspace is sign invariant
    for j in range(U.shape[1]):
        if U[np.argmax(abs(U[:,j])),j]<0:U[:,j]*=-1
    return base,U[:,:k].copy(),s,models

def fit_joint_basis(tapes,base,U,iterations=12):
    """Affine controlled adaptation of Modi et al. joint LS; source only, bounded ALS.

    Fixed source mean, no ridge in source objective. This is NOT their Adam run or
    a claim that ALS finds the global minimizer assumed by their estimation theorem.
    """
    n=tapes[0][1].shape[1];d=len(base);k=U.shape[1]
    Ds=[np.vstack([design(z,n) for z in Z]) for Z,Y in tapes]
    vs=[Y.reshape(-1)-D@base for (Z,Y),D in zip(tapes,Ds)]
    losses=[]
    for i in range(iterations+1):
        cs=[np.linalg.lstsq(D@U,v,rcond=None)[0] for D,v in zip(Ds,vs)]
        losses.append(float(sum(np.sum((D@U@c-v)**2) for D,v,c in zip(Ds,vs,cs))))
        if i==iterations:break
        X=np.vstack([np.kron(c.reshape(1,-1),D) for c,D in zip(cs,Ds)])
        raw=np.linalg.lstsq(X,np.concatenate(vs),rcond=None)[0].reshape(d,k,order='F')
        U=np.linalg.qr(raw)[0]
    return U,losses

def transport(base0,U0,c0,base1,U1):
    old=base0+U0@c0;c1=U1.T@(old-base1);new=base1+U1@c1
    return c1,new-old
