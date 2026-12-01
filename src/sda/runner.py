import argparse, csv, json, pathlib, time, hashlib, pickle, tracemalloc
import numpy as np
from threadpoolctl import threadpool_info
from .identification import FullStats,CoeffStats,fit_source_basis,fit_joint_basis,mat,vec
from .systems import family,tape
from .lqr import solve,cost,bellman_gap
from .memory import inventory

def sha(path):return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()

def run(profile=False,audit=False,verified=False,output=None):
    root=pathlib.Path('.');cfg=json.loads((root/'configs/development.json').read_text())
    out=pathlib.Path(output) if output else root/'results/C2'/('linear_verified' if verified else 'profile_allocation_audit' if profile and audit else 'profile' if profile else 'linear_resource_audit' if audit else 'linear');out.mkdir(parents=True,exist_ok=False)
    manifest={'config_sha256':sha('configs/development.json'),'protocol_sha256':sha('protocols/C2_development.md'),
      'mode':'development_profile' if profile else 'development','seeds':cfg['seeds'][:1] if profile else cfg['seeds'],
      'threadpools':threadpool_info(),'sources':{str(p):sha(p) for p in pathlib.Path('src').rglob('*.py')}}
    assert all(x['num_threads']==1 for x in manifest['threadpools'])
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
    n=cfg['n'];p=n+cfg['m'];H=cfg['horizon'];W=.01*np.eye(n);R=np.eye(cfg['m'])
    rows=[];source_rows=[];memory=[];models=[];truth=[];spectra=[];timings=[]
    saved_tapes={};start=time.process_time();max_bellman=0.;tracemalloc.start();phases=[]
    def phase(label):
        if audit:
            current,peak=tracemalloc.get_traced_memory()
            phases.append({'phase':label,'current_bytes':current,'peak_bytes':peak})
            (out/'allocation_phases.json').write_text(json.dumps(phases,indent=2))
            if verified:assert peak<=cfg['budget']['scratch_cap_bytes'], 'Total traced allocations exceed scratch ceiling'
    for si,seed in enumerate(manifest['seeds']):
        truebase,trueU,sources,targets=family(seed,si,cfg)
        stapes=[tape(M,seed,1,j,200) for j,M in enumerate(sources)]
        ttapes=[tape(targets[r],seed,2,v,100) for v,r in enumerate(cfg['visits'])]
        for j,(Z,Y) in enumerate(stapes):saved_tapes[f'{seed}_source_{j}_Z']=Z;saved_tapes[f'{seed}_source_{j}_Y']=Y
        for j,(Z,Y) in enumerate(ttapes):saved_tapes[f'{seed}_visit_{j}_Z']=Z;saved_tapes[f'{seed}_visit_{j}_Y']=Y
        saved_tapes[f'{seed}_source_truth']=np.array(sources);saved_tapes[f'{seed}_target_truth']=np.array(targets)
        for budget in (cfg['source_budgets'][:1] if profile else cfg['source_budgets']):
            ts=time.process_time();tapes=[(Z[:budget],Y[:budget]) for Z,Y in stapes]
            base,U4,s,sm=fit_source_basis(tapes,4)
            pca_cpu=time.process_time()-ts;tj=time.process_time()
            Ujoint,losses=fit_joint_basis(tapes,base,U4[:,:2],cfg['joint_iterations'])
            joint_cpu=time.process_time()-tj
            assert np.max(np.diff(losses))<1e-8
            phase(f'{seed}_{budget}_source')
            var=float(np.mean((sm-base[:,None])**2));eb_beta=.01/max(var,cfg['prior_variance_floor'])
            for j,M in enumerate(sources):source_rows.append({'suite':seed,'budget':budget,'source_id':j,
                'model_error':float(np.linalg.norm(sm[:,j]-vec(M))),'transitions':budget})
            oracle_s=np.linalg.svd(np.column_stack([vec(M) for M in sources])-np.mean(np.column_stack([vec(M) for M in sources]),axis=1)[:,None],compute_uv=False)
            spectra.append({'suite':seed,'budget':budget,'estimated':s.tolist(),'truth_diagnostic':oracle_s.tolist(),
                'joint_objectives':losses,'empirical_variance':var,'empirical_bayes_beta':eb_beta,
                'pretrain_cpu_seconds':time.process_time()-ts,'pca_cpu_seconds':pca_cpu,'joint_extra_cpu_seconds':joint_cpu,
                'pretrain_tape_bytes':sum(Z.nbytes+Y.nbytes for Z,Y in tapes),
                'source_model_bytes':sm.nbytes,'pca_workspace_lower_bound':sm.nbytes*2+U4.nbytes+s.nbytes,
                'joint_design_bytes':sum(budget*n*(n*p)*2*8 for _ in sources)})
            arms={name:{} for name in ['Independent','ModelBank','Prior','EmpiricalBayes','Pooled','BaseOnly','PCA1','PCA2','PCA4','Joint2','LeeLS2','OracleBasis','OraclePlant']}
            pooled=FullStats(n,p)
            for Z,Y in tapes:
                for z,y in zip(Z,Y):pooled.update(z,y)
            arms['Pooled']['shared']=pooled;arms['BaseOnly']['shared']=mat(base,n)
            bases={'PCA1':(base,U4[:,:1].copy()),'PCA2':(base,U4[:,:2].copy()),'PCA4':(base,U4),
                 'Joint2':(base,Ujoint),'LeeLS2':(base,U4[:,:2].copy()),'OracleBasis':(truebase,trueU)}
            for name,(b,U) in bases.items():arms[name]['representation']=(b,U)
            arms['ModelBank']['snapshots']={};times={a:{'updates':0.,'evaluation':0.,'solves':0} for a in arms}
            acquired={};seen=set()
            for visit,r in enumerate(cfg['visits']):
                recurrence=r in seen;Z,Y=ttapes[visit];Mtrue=targets[r];tm=vec(Mtrue)
                if not recurrence:
                    arms['Independent'][r]=FullStats(n,p)
                    arms['Prior'][r]=FullStats(n,p,mat(base,n))
                    arms['EmpiricalBayes'][r]=FullStats(n,p,mat(base,n),eb_beta)
                    for name,(b,U) in bases.items():arms[name][r]=CoeffStats(b,U,n,0. if name=='LeeLS2' else .01)
                snapshots=arms['ModelBank']['snapshots']
                arms['ModelBank']['current_label']=r
                arms['ModelBank']['current']=FullStats(n,p,snapshots.get(r))
                for offset in range(101):
                    if offset:
                        z,y=Z[offset-1],Y[offset-1]
                        for name,bank in arms.items():
                            t=time.process_time()
                            if name in ['Independent','Prior','EmpiricalBayes'] or name in bases:bank[r].update(z,y)
                            elif name=='Pooled':pooled.update(z,y)
                            elif name=='ModelBank':bank['current'].update(z,y)
                            times[name]['updates']+=time.process_time()-t
                    if offset not in cfg['offsets']:continue
                    opt={}
                    for qi,q in enumerate(cfg['goals']):
                        Q=np.diag(q);Kopt,Ps=solve(Mtrue,Q,R,H);Jopt=cost(Mtrue,Kopt,Q,R,W);opt[qi]=(Q,Kopt,Ps,Jopt)
                    for name,bank in arms.items():
                        t=time.process_time();coeferr=None;sigma=None;mismatch=None
                        if name in ['Independent','Prior','EmpiricalBayes'] or name in bases:
                            M=bank[r].model();sigma=bank[r].excitation()
                        elif name=='Pooled':M=pooled.model();sigma=pooled.excitation()
                        elif name=='BaseOnly':M=mat(base,n)
                        elif name=='ModelBank':M=bank['current'].model();sigma=bank['current'].excitation()
                        else:M=Mtrue
                        if name in bases:
                            b,U=bases[name];ct=U.T@(tm-b);mismatch=float(np.linalg.norm(tm-b-U@ct))
                            coeferr=float(np.linalg.norm(bank[r].coefficients()-ct))
                        model_idx=len(models);models.append(M.copy());truth.append(Mtrue.copy())
                        mem=inventory(bank)
                        for qi,(Q,Kopt,Ps,Jopt) in opt.items():
                            K,_=solve(M,Q,R,H);J=cost(Mtrue,K,Q,R,W);bd=bellman_gap(Mtrue,K,Kopt,Ps,R,W)
                            delta=abs(J-Jopt-bd);max_bellman=max(max_bellman,delta/max(1.,J))
                            assert np.isfinite(J) and delta<=1e-9*max(1.,J)
                            old=acquired.get((r,name,qi))
                            rows.append({'suite':seed,'budget':budget,'visit':visit,'regime':r,'recurrence':int(recurrence),'offset':offset,
                              'goal':qi,'method':name,'J':J,'J_oracle':Jopt,'excess':J-Jopt,'normalized_excess':(J-Jopt)/Jopt,
                              'model_error':float(np.linalg.norm(M-Mtrue)),'representation_residual':mismatch,'coefficient_error':coeferr,
                              'sigma_min':sigma,'retention_delta':J-old if recurrence and offset==0 and old is not None else None,
                              'model_index':model_idx,**mem})
                            times[name]['solves']+=1
                            if offset==100:acquired[(r,name,qi)]=J
                        times[name]['evaluation']+=time.process_time()-t
                    if offset==100:snapshots[r]=arms['ModelBank']['current'].model().copy()
                seen.add(r)
                for name,bank in arms.items():memory.append({'suite':seed,'budget':budget,'visit':visit,'method':name,**inventory(bank)})
            timings.append({'suite':seed,'budget':budget,'arms':times})
            # Final checkpoints for independent audit only; never reopened by experiment.
            with (out/f'checkpoint_{seed}_{budget}.pkl').open('wb') as f:pickle.dump(arms,f,protocol=5)
            phase(f'{seed}_{budget}_target')
        print(f'completed suite {seed}',flush=True)
    for filename,data in [('raw.csv',rows),('source.csv',source_rows),('memory.csv',memory)]:
        with (out/filename).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
        phase(filename)
    np.savez_compressed(out/'evaluation_models.npz',models=np.array(models),truth=np.array(truth))
    phase('evaluation_models_serialized')
    np.savez_compressed(out/'tapes_evaluator_only.npz',**saved_tapes)
    phase('tapes_serialized')
    (out/'spectra.json').write_text(json.dumps(spectra,indent=2));(out/'timings.json').write_text(json.dumps(timings,indent=2))
    current,peak=tracemalloc.get_traced_memory()
    if audit:(out/'allocation_top.json').write_text(json.dumps([str(x) for x in tracemalloc.take_snapshot().statistics('lineno')[:20]],indent=2))
    tracemalloc.stop()
    info={'rows':len(rows),'cpu_seconds':time.process_time()-start,'max_relative_bellman_residual':max_bellman,
          'tracemalloc_peak_bytes':peak,'all_outcomes_retained':True,'failures':0}
    (out/'completion.json').write_text(json.dumps(info,indent=2));print(json.dumps(info))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--profile',action='store_true');p.add_argument('--audit',action='store_true');p.add_argument('--verified',action='store_true');p.add_argument('--output');args=p.parse_args();run(args.profile,args.audit,args.verified,args.output)
