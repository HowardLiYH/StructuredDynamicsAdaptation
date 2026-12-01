"""Independent arithmetic reconstruction from saved models and raw records."""
import csv,json,pathlib,pickle,hashlib,numpy as np
from sda.numeric import eye
from sda.identification import FullStats,CoeffStats,batch_full,design,mat,vec
from sda.memory import inventory
from sda.systems import family,tape
from sda.physical import PhysicsStats

root=pathlib.Path('results/C2');p=root/'linear_verified';rows=list(csv.DictReader((p/'raw.csv').open()))
cfg=json.loads(pathlib.Path('configs/development.json').read_text());arr=np.load(p/'evaluation_models.npz');models=arr['models'];truth=arr['truth']
assert len(rows)==14976 and models.shape==(7488,4,6)
keys=[tuple(r[k] for k in ['suite','budget','visit','offset','goal','method']) for r in rows];assert len(keys)==len(set(keys))
original=list(csv.DictReader((root/'linear/raw.csv').open()))
same_columns=set(rows[0])-{'reachable_heap_bytes','checkpoint_bytes'}
assert all(all(a[k]==b[k] for k in same_columns) for a,b in zip(rows,original))
maxerr=0.;minexcess=0.;checks=0
for row in rows:
    idx=int(row['model_index']);M=models[idx];T=truth[idx];n=4;m=2;Q=np.diag(cfg['goals'][int(row['goal'])]);R=eye(m)
    A=M[:,:n];B=M[:,n:];P=Q.copy();Ks=[]
    # Independent compact Riccati form, unlike the closed-loop form in lqr.solve.
    for t in range(30):
        G=R+B.T@P@B;C=B.T@P@A;K=-np.linalg.solve(G,C)
        P=Q+A.T@P@A-C.T@np.linalg.solve(G,C);P=(P+P.T)/2;Ks.append(K)
    # Backward fixed-policy cost on truth, unlike forward second moments in lqr.cost.
    V=Q.copy();constant=0.;At=T[:,:n];Bt=T[:,n:]
    for K in Ks:
        constant+=.01*np.trace(V);F=At+Bt@K;V=Q+K.T@R@K+F.T@V@F
    J=float(np.trace(V)+constant);err=abs(J-float(row['J']))/max(1.,abs(J));maxerr=max(maxerr,err)
    assert err<1e-9
    ex=float(row['J'])-float(row['J_oracle']);minexcess=min(minexcess,ex)
    assert abs(ex-float(row['excess']))<1e-9*max(1.,abs(J));checks+=1
expected_bytes={'Independent':1440,'Prior':1632,'EmpiricalBayes':1632,'Pooled':360,'BaseOnly':192,
 'PCA1':448,'PCA2':736,'PCA4':1408,'Joint2':736,'LeeLS2':736,'OracleBasis':736,'OraclePlant':0,'ModelBank':1320}
restored_bytes={**expected_bytes,'Prior':2208,'EmpiricalBayes':2208}
online=list(csv.DictReader((p/'memory.csv').open()))
for r in online:
    if r['visit']=='7':assert int(r['ndarray_bytes'])==expected_bytes[r['method']]
checkpoint_memory=[]
checkpoint_checks=0
for file in p.glob('checkpoint_*.pkl'):
    arms=pickle.loads(file.read_bytes())
    for name,bank in arms.items():
        observed=inventory(bank)
        assert observed['ndarray_bytes']==restored_bytes[name],(name,observed)
        checkpoint_memory.append({'file':file.name,'method':name,**observed})
        for obj in bank.values():
            if isinstance(obj,(FullStats,CoeffStats)):
                clone=pickle.loads(pickle.dumps(obj));z=np.linspace(-.3,.7,6);y=np.arange(4)*.1
                obj.update(z,y);clone.update(z,y);np.testing.assert_array_equal(obj.model(),clone.model());checkpoint_checks+=1
data=np.load(p/'tapes_evaluator_only.npz');split_checks=0
for si,seed in enumerate(cfg['seeds']):
    b,U,src,tgt=family(seed,si,cfg)
    np.testing.assert_array_equal(data[f'{seed}_source_truth'],src);np.testing.assert_array_equal(data[f'{seed}_target_truth'],tgt)
    for j,M in enumerate(src):
        Z,Y=tape(M,seed,1,j,200);np.testing.assert_array_equal(Z,data[f'{seed}_source_{j}_Z']);np.testing.assert_array_equal(Y,data[f'{seed}_source_{j}_Y']);split_checks+=1
    for v,r in enumerate(cfg['visits']):
        Z,Y=tape(tgt[r],seed,2,v,100);np.testing.assert_array_equal(Z,data[f'{seed}_visit_{v}_Z']);np.testing.assert_array_equal(Y,data[f'{seed}_visit_{v}_Y']);split_checks+=1
    # Check target coefficient stats against a batch fit on both causal visits.
    arms=pickle.loads((p/f'checkpoint_{seed}_200.pkl').read_bytes())
    for r in range(4):
        visits=[v for v,x in enumerate(cfg['visits']) if x==r]
        Z=np.concatenate([data[f'{seed}_visit_{v}_Z'] for v in visits]);Y=np.concatenate([data[f'{seed}_visit_{v}_Y'] for v in visits])
        np.testing.assert_allclose(arms['Independent'][r].model(),batch_full(Z,Y),rtol=1e-9,atol=1e-10)
        obj=arms['PCA2'][r];D=np.vstack([design(z,4) for z in Z]);F=D@obj.U
        c=np.linalg.solve(F.T@F+.01*eye(2),F.T@(Y.reshape(-1)-D@obj.base))
        np.testing.assert_allclose(c,obj.coefficients(),rtol=1e-9,atol=1e-10)
physical=root/'physical';pr=list(csv.DictReader((physical/'raw.csv').open()));assert len(pr)==4032
for file in physical.glob('checkpoint_*.pkl'):
    arms=pickle.loads(file.read_bytes())
    for name in ['Independent','Prior','PCA1','Physics']:
        for obj in arms[name].values():
            clone=pickle.loads(pickle.dumps(obj));z=np.array([.1,-.1,.2]);y=np.array([.12,.05]);obj.update(z,y);clone.update(z,y)
            np.testing.assert_array_equal(obj.model(),clone.model());checkpoint_checks+=1
result={'passed':True,'independent_cost_checks':checks,'max_relative_cost_reconstruction_error':maxerr,
 'min_absolute_excess':minexcess,'original_scientific_columns_identical':True,'checkpoint_next_step_checks':checkpoint_checks,
 'tape_exact_regeneration_checks':split_checks,'online_ndarray_bytes':expected_bytes,'restored_ndarray_bytes':restored_bytes,'physical_rows':len(pr),
 'linear_traced_peak':json.loads((p/'completion.json').read_text())['tracemalloc_peak_bytes'],
 'physical_traced_peak':json.loads((physical/'completion.json').read_text())['tracemalloc_peak_bytes'],
 'reporting_runs_executed':0}
(root/'verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
with (root/'checkpoint_memory.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(checkpoint_memory[0]));writer.writeheader();writer.writerows(checkpoint_memory)
