"""Pinned Gymnasium development check, observation-only identification."""
import csv,json,pathlib,hashlib,time,pickle,tracemalloc
import numpy as np
import gymnasium as gym
from gymnasium.envs.classic_control import pendulum
from .identification import FullStats,CoeffStats,fit_source_basis,mat,vec
from .lqr import solve
from .memory import inventory

def state(obs):return np.array([np.arctan2(float(obs[1]),float(obs[0])),float(obs[2])])
def linear(alpha):return np.array([[1+.05*alpha,.05,.0075],[alpha,1.,.15]])

class PhysicsStats:
    def __init__(self,source_alpha):self.prior=float(source_alpha);self.g=0.;self.b=0.;self.count=0
    def update(self,z,y):
        f=np.sin(z[0]);a=y[1]-z[1]-.15*z[2];self.g+=f*f;self.b+=f*a;self.count+=1
    def alpha(self):return self.b/self.g if self.g>1e-14 else self.prior
    def model(self):return linear(self.alpha())

def make(g):return gym.make('Pendulum-v1',g=float(g))
def collect(g,seed,role,index,T):
    env=make(g);r=np.random.default_rng(np.random.SeedSequence([seed,role,index]));Z=[];Y=[];reset_ids=[]
    for t in range(T):
        reset_seed=int(r.integers(0,2**31-1));reset_ids.append(reset_seed)
        obs,_=env.reset(seed=reset_seed,options={'x_init':.2,'y_init':.2});x=state(obs);u=float(r.uniform(-1,1))
        obs,_,_,_,_=env.step(np.array([u]));Z.append(np.r_[x,u]);Y.append(state(obs))
    env.close();return np.array(Z),np.array(Y),reset_ids

def evaluate(M,g,reset_seed,H):
    env=make(g);obs,_=env.reset(seed=int(reset_seed),options={'x_init':.2,'y_init':.2})
    K,_=solve(M,np.diag([1.,.1]),np.array([[.001]]),H,np.zeros((2,2)))
    J=0.;clipped=0;max_theta=0.;max_speed=0.;traj=[]
    for t in range(H):
        x=state(obs);raw=float((K[t]@x)[0]);u=float(np.clip(raw,-2,2));clipped+=int(abs(raw)>2)
        obs,reward,_,_,_=env.step(np.array([u]));J-=reward
        max_theta=max(max_theta,abs(x[0]));max_speed=max(max_speed,abs(x[1]));traj.append([float(x[0]),float(x[1]),u,float(-reward)])
    env.close();return float(J),clipped,max_theta,max_speed,traj

def verify_contract():
    env=make(9);obs,_=env.reset(seed=310201,options={'x_init':.2,'y_init':.2});x=state(obs);u=.4
    obs,_,_,_,_=env.step(np.array([u]));y=state(obs)
    w=x[1]+(.075*9*np.sin(x[0])+.15*u);expected=np.array([x[0]+.05*w,w])
    error=float(np.max(abs(y-expected)));assert error<2e-7
    env.unwrapped.state=np.array([1.,7.99]);obs,_,_,_,_=env.step(np.array([20.]));y=state(obs)
    assert abs(y[1]-8)<1e-7 and env.unwrapped.last_u==2.
    env.close();return {'one_step_max_error':error,'tolerance':2e-7,'torque_clip':2.,'speed_clip':8.,'passed':True}

def run(output=None):
    root=pathlib.Path('.');out=pathlib.Path(output) if output else root/'results/C2/physical';out.mkdir(parents=True,exist_ok=False)
    cfg=json.loads((root/'configs/development.json').read_text());c=cfg['physical'];seed=c['seed'];start=time.process_time();tracemalloc.start()
    manifest={'gymnasium':gym.__version__,'pendulum_source_sha256':hashlib.sha256(pathlib.Path(pendulum.__file__).read_bytes()).hexdigest(),
      'source_url':'https://github.com/Farama-Foundation/Gymnasium/blob/v1.2.2/gymnasium/envs/classic_control/pendulum.py',
      'config_sha256':hashlib.sha256((root/'configs/development.json').read_bytes()).hexdigest(),'contract':verify_contract(),
      'learner_inputs':'angle/velocity reconstructed from float32 observation, action, observed ID; gravity excluded',
      'common_known_physics':'m=l=1, dt=.05, torque gain .15 in velocity update; available to every method',
      'reference':'true-parameter linearized finite horizon LQR, not nonlinear optimum'}
    assert gym.__version__=='1.2.2'
    sources=[collect(g,seed,1,j,200) for j,g in enumerate(c['source_g'])]
    targets=[collect(c['target_g'][r],seed,2,v,100) for v,r in enumerate(c['sequence'])]
    erng=np.random.default_rng(np.random.SeedSequence([seed,3]));eval_seeds=erng.integers(0,2**31-1,size=c['eval_resets']).tolist()
    manifest['source_reset_seeds']=[x[2] for x in sources];manifest['target_reset_seeds']=[x[2] for x in targets];manifest['eval_reset_seeds']=eval_seeds
    sets=[set(sum(manifest['source_reset_seeds'],[])),set(sum(manifest['target_reset_seeds'],[])),set(eval_seeds)]
    assert not sets[0]&sets[1] and not sets[0]&sets[2] and not sets[1]&sets[2]
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2));rows=[];trajs=[];prep=[];saved={}
    for role,tapes in [('source',sources),('target',targets)]:
        for j,(Z,Y,seeds) in enumerate(tapes):saved[f'{role}_{j}_Z']=Z;saved[f'{role}_{j}_Y']=Y
    for budget in cfg['source_budgets']:
        ts=time.process_time();tapes=[(Z[:budget],Y[:budget]) for Z,Y,_ in sources]
        base,U,s,models=fit_source_basis(tapes,1)
        alpha=[]
        for Z,Y in tapes:
            f=np.sin(Z[:,0]);alpha.append(float(f@(Y[:,1]-Z[:,1]-.15*Z[:,2])/(f@f)))
        source_alpha=float(np.mean(alpha));pooled=FullStats(2,3)
        for Z,Y in tapes:
            for z,y in zip(Z,Y):pooled.update(z,y)
        arms={name:{} for name in ['Independent','Prior','Pooled','BaseOnly','PCA1','Physics','TrueParameter']}
        arms['Pooled']['shared']=pooled;arms['BaseOnly']['shared']=base
        prep.append({'budget':budget,'source_transitions':4*budget,'cpu_seconds':time.process_time()-ts,'source_alpha_estimates':alpha,'spectrum':s.tolist(),
           'source_model_errors':[float(np.linalg.norm(models[:,j]-vec(linear(.075*g)))) for j,g in enumerate(c['source_g'])],
           'source_tape_bytes':4*budget*5*8})
        seen=set();last={}
        for visit,r in enumerate(c['sequence']):
            recurrence=r in seen;Z,Y,_=targets[visit];g=c['target_g'][r]
            if not recurrence:
                arms['Independent'][r]=FullStats(2,3);arms['Prior'][r]=FullStats(2,3,mat(base,2))
                arms['PCA1'][r]=CoeffStats(base,U,2);arms['Physics'][r]=PhysicsStats(source_alpha)
            for offset in range(101):
                if offset:
                    for name in ['Independent','Prior','PCA1','Physics']:arms[name][r].update(Z[offset-1],Y[offset-1])
                    pooled.update(Z[offset-1],Y[offset-1])
                if offset not in cfg['offsets']:continue
                for name,bank in arms.items():
                    if name=='Pooled':M=pooled.model()
                    elif name=='BaseOnly':M=mat(base,2)
                    elif name=='TrueParameter':M=linear(.075*g)
                    else:M=bank[r].model()
                    for j,es in enumerate(eval_seeds):
                        J,cl,mt,mv,tr=evaluate(M,g,es,c['horizon']);old=last.get((r,name,j))
                        row={'budget':budget,'visit':visit,'regime':r,'recurrence':int(recurrence),'offset':offset,'method':name,'reset_id':j,
                          'J':J,'clipped_steps':cl,'max_abs_angle':mt,'max_abs_velocity':mv,
                          'model_error_to_local_truth':float(np.linalg.norm(M-linear(.075*g))),
                          'gravity_estimate':bank[r].alpha()/.075 if name=='Physics' else None,
                          'retention_delta':J-old if recurrence and offset==0 else None,**inventory(bank)}
                        rows.append(row)
                        if offset==100:last[(r,name,j)]=J
                        if budget==200 and j==0 and offset in [0,10,100]:
                            for t,data in enumerate(tr):trajs.append({'visit':visit,'offset':offset,'method':name,'t':t,'theta':data[0],'velocity':data[1],'torque':data[2],'cost':data[3]})
            seen.add(r)
        with (out/f'checkpoint_{budget}.pkl').open('wb') as f:pickle.dump(arms,f,protocol=5)
    for filename,data in [('raw.csv',rows),('trajectories.csv',trajs)]:
        with (out/filename).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    np.savez_compressed(out/'tapes_observations.npz',**saved)
    (out/'pretraining.json').write_text(json.dumps(prep,indent=2))
    current,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    assert peak<=cfg['budget']['scratch_cap_bytes']
    completion={'rows':len(rows),'cpu_seconds':time.process_time()-start,'contract_verified':True,'failures':0,'tracemalloc_peak_bytes':peak}
    (out/'completion.json').write_text(json.dumps(completion,indent=2));print(json.dumps(completion))

if __name__=='__main__':run()
