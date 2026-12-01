"""Descriptive development analysis. No p-values, selection, or new experiments."""
import csv,json,pathlib,collections,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=pathlib.Path('results/C2');fig=root/'figures';fig.mkdir(exist_ok=True)
linear=root/('linear_verified' if (root/'linear_verified/raw.csv').exists() else 'linear')
def read(path):
    rows=list(csv.DictReader(path.open()))
    for row in rows:
        for k,v in row.items():
            if k=='method':continue
            if v=='':row[k]=None
            else:
                try:row[k]=float(v)
                except ValueError:pass
    return rows
def mean(rows,key):return float(np.mean([r[key] for r in rows]))
def select(rows,**kw):return [r for r in rows if all(r[k]==v for k,v in kw.items())]
def dumpcsv(path,rows):
    with path.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
rows=read(linear/'raw.csv');methods=list(dict.fromkeys(r['method'] for r in rows));seeds=sorted(set(r['suite'] for r in rows));budgets=[50,100,200]
stages={'new_early':lambda r:not r['recurrence'] and r['offset'] in [10,20],
        'return_zero':lambda r:r['recurrence'] and r['offset']==0,
        'first_acquired':lambda r:not r['recurrence'] and r['offset']==100,
        'return_recovered':lambda r:r['recurrence'] and r['offset']==100}
units=[]
for s in seeds:
 for b in budgets:
  for g in [0,1]:
   for m in methods:
    cell=select(rows,suite=s,budget=b,goal=g,method=m)
    for stage,test in stages.items():
     rs=[r for r in cell if test(r)]
     units.append({'suite':int(s),'budget':b,'goal':g,'method':m,'stage':stage,'J':mean(rs,'J'),'J_oracle':mean(rs,'J_oracle'),
       'normalized_excess':mean(rs,'normalized_excess'),'worst_normalized_excess':max(r['normalized_excess'] for r in rs),
       'model_error':mean(rs,'model_error'),'n_nested_records':len(rs)})
dumpcsv(root/'suite_summary.csv',units)
aggregate=[]
for b in budgets:
 for g in [0,1]:
  for m in methods:
   for stage in stages:
    rs=select(units,budget=b,goal=g,method=m,stage=stage)
    aggregate.append({'budget':b,'goal':g,'method':m,'stage':stage,'mean_J':mean(rs,'J'),
       'mean_J_oracle':mean(rs,'J_oracle'),'mean_normalized_excess':mean(rs,'normalized_excess'),
       'min_suite_normalized_excess':min(r['normalized_excess'] for r in rs),'max_suite_normalized_excess':max(r['normalized_excess'] for r in rs),
       'independent_development_suites':4})
dumpcsv(root/'aggregate_summary.csv',aggregate)
ret={m:max(abs(r['retention_delta']) for r in rows if r['method']==m and r['retention_delta'] is not None) for m in methods}
gaps=[]
for b in budgets:
 for s in seeds:
  for g in [0,1]:
   for stage in ['new_early','return_zero']:
    p=select(units,budget=b,suite=s,goal=g,method='PCA2',stage=stage)[0]
    for ref in ['Independent','EmpiricalBayes','Prior','BaseOnly','Joint2']:
     q=select(units,budget=b,suite=s,goal=g,method=ref,stage=stage)[0]
     gaps.append({'budget':b,'suite':int(s),'goal':g,'stage':stage,'reference':ref,'PCA2_minus_reference':p['normalized_excess']-q['normalized_excess']})
dumpcsv(root/'paired_development_differences.csv',gaps)
summary={'status':'exploratory','linear_source':str(linear),'n_rows':len(rows),'independent_suites':4,
 'max_abs_retention_delta_by_arm':ret,'max_pca2_disadvantage_to_empirical_bayes':max(r['PCA2_minus_reference'] for r in gaps if r['reference']=='EmpiricalBayes'),
 'material_difference':.05,'aggregate':aggregate,'interpretation':'Descriptive means and ranges, no confirmatory tests.'}

plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':140})
colors={m:plt.get_cmap('tab20')(i/len(methods)) for i,m in enumerate(methods)}
for b in budgets:
 for g in [0,1]:
  f,axs=plt.subplots(2,4,figsize=(15,7),sharex=True)
  for j,s in enumerate(seeds):
   for ri,rec in enumerate([0,1]):
    ax=axs[ri,j]
    for m in methods:
     vals=[mean(select(rows,suite=s,budget=b,goal=g,method=m,recurrence=rec,offset=x),'normalized_excess') for x in [0,5,10,20,50,100]]
     ax.plot([0,5,10,20,50,100],vals,label=m,color=colors[m],lw=1.2,marker='.',ms=3)
    ax.set_yscale('symlog',linthresh=.01);ax.axhline(.05,color='black',ls=':',lw=.7)
    ax.set_title(f'{int(s)} | {"new" if rec==0 else "return"}');ax.set_xlabel('New transitions this visit')
    if j==0:ax.set_ylabel('True LQR normalized excess')
  handles,labels=axs[0,0].get_legend_handles_labels();f.legend(handles,labels,loc='lower center',ncol=7,fontsize=8)
  f.suptitle(f'EXPLORATORY: all arms; source {b}/regime; goal {g}; nested regime means')
  f.tight_layout(rect=[0,.09,1,.95]);f.savefig(fig/f'adaptation_source{b}_goal{g}.png');plt.close(f)
spec=json.loads((linear/'spectra.json').read_text());f,axs=plt.subplots(1,4,figsize=(14,3.7))
for ax,s in zip(axs,seeds):
 for b in budgets:
  r=next(x for x in spec if x['suite']==s and x['budget']==b)
  ax.plot(range(1,7),r['estimated'],marker='.',label=f'Estimated {b}')
 ax.plot(range(1,7),r['truth_diagnostic'],'k--',label='Truth diagnostic')
 ax.set_title(str(int(s)));ax.set_xlabel('Singular value index');ax.set_yscale('log')
axs[0].set_ylabel('Centered source-model singular value');axs[-1].legend(fontsize=7)
f.suptitle('EXPLORATORY: source PCA spectrum includes estimation noise');f.tight_layout();f.savefig(fig/'spectrum.png');plt.close(f)
f,axs=plt.subplots(2,4,figsize=(14,7))
for j,s in enumerate(seeds):
 for m in ['PCA1','PCA2','PCA4','Joint2','LeeLS2','OracleBasis']:
  rs=select(rows,suite=s,budget=200,goal=0,recurrence=0,method=m)
  axs[0,j].plot([0,5,10,20,50,100],[mean(select(rs,offset=x),'coefficient_error') for x in [0,5,10,20,50,100]],label=m,color=colors[m])
  axs[1,j].bar(m,mean(rs,'representation_residual'),color=colors[m])
 axs[0,j].set_title(str(int(s)));axs[0,j].set_xlabel('New transitions');axs[1,j].tick_params(axis='x',rotation=60)
axs[0,0].set_ylabel('Coefficient error norm');axs[1,0].set_ylabel('True representation residual norm');axs[0,3].legend(fontsize=7)
f.suptitle('EXPLORATORY: coefficient error and target mismatch (source 200, new regimes)');f.tight_layout();f.savefig(fig/'coefficient_and_mismatch.png');plt.close(f)
f,ax=plt.subplots(figsize=(8,4));R=np.arange(1,51)
for label,v in [('Full snapshots',24*R),('Full stats',45*R),('Rank2 snapshots',72+2*R),('Rank2 stats only',72+5*R),('Rank2 snapshots+stats',72+7*R)]:ax.plot(R,8*v,label=label)
ax.set(xlabel='Retained regimes',ylabel='Float64 payload bytes',title='ANALYTIC: shared overhead included; metadata excluded');ax.legend();f.tight_layout();f.savefig(fig/'memory_scaling.png');plt.close(f)
f,axs=plt.subplots(1,2,figsize=(8,4))
ang=np.pi/4;u=np.array([np.cos(ang),np.sin(ang)]);old=np.array([1.,0.]);new=u*(u@old)
for ax,title,v in [(axs[0],'Same-span coordinate sign flip',old),(axs[1],'Changed span: projection loses a component',new)]:
 ax.axhline(0,color='grey',lw=.5);ax.axvline(0,color='grey',lw=.5)
 ax.arrow(0,0,*old,color='C0',width=.015,length_includes_head=True,label='Stored model')
 ax.arrow(0,0,*v,color='C1',width=.008,length_includes_head=True,label='Transported model')
 ax.set(xlim=(-.2,1.2),ylim=(-.2,1.2),title=title);ax.set_aspect('equal')
axs[1].plot([0,1],[0,1],'k--',lw=.6);axs[1].legend(fontsize=8);f.suptitle('ANALYTIC illustration, not a trained candidate');f.tight_layout();f.savefig(fig/'transport_geometry.png');plt.close(f)

physical=root/'physical'
if (physical/'raw.csv').exists():
 pr=read(physical/'raw.csv');pm=list(dict.fromkeys(r['method'] for r in pr));pu=[]
 for b in budgets:
  for m in pm:
   for stage,test in stages.items():
    rr=[r for r in pr if r['budget']==b and r['method']==m and test(r)]
    pu.append({'budget':b,'method':m,'stage':stage,'mean_native_J':mean(rr,'J'),'max_native_J':max(r['J'] for r in rr),'clipped_steps':sum(r['clipped_steps'] for r in rr)})
 dumpcsv(root/'physical_summary.csv',pu);summary['physical']=pu
 summary['physics_max_gravity_error_after5']=max(abs(r['gravity_estimate']-[8,12][int(r['regime'])]) for r in pr if r['method']=='Physics' and r['offset']>=5)
 summary['physical_max_retention_delta']={m:max(abs(r['retention_delta']) for r in pr if r['method']==m and r['retention_delta'] is not None) for m in pm}
 f,axs=plt.subplots(1,2,figsize=(10,4))
 for rec,ax in enumerate(axs):
  for m in pm:
   rr=select(pr,budget=200,recurrence=rec,method=m)
   ax.plot([0,5,10,20,50,100],[mean(select(rr,offset=x),'J') for x in [0,5,10,20,50,100]],marker='.',label=m)
  ax.set_title('New regimes' if rec==0 else 'Returning regimes');ax.set_xlabel('New transitions');ax.set_yscale('symlog',linthresh=.1)
 axs[0].set_ylabel('Mean native 30-step cost');axs[1].legend(fontsize=7);f.suptitle('EXPLORATORY Pendulum: source 200; true-parameter LQR is not nonlinear optimum')
 f.tight_layout();f.savefig(fig/'pendulum_adaptation.png');plt.close(f)
 tr=read(physical/'trajectories.csv');f,axs=plt.subplots(1,2,figsize=(10,4))
 for v,ax in zip([0,2],axs):
  for m in pm:
   rr=select(tr,visit=v,offset=10,method=m);ax.plot([r['t']*.05 for r in rr],[r['theta'] for r in rr],label=m)
  ax.set(title=f'Visit {v}, first paired reset, after 10',xlabel='Time (seconds)',ylabel='Angle (rad)')
 axs[1].legend(fontsize=7);f.suptitle('EXPLORATORY near-upright Pendulum trajectories');f.tight_layout();f.savefig(fig/'pendulum_trajectories.png');plt.close(f)

(root/'summary.json').write_text(json.dumps(summary,indent=2))
print('budget=200, goal=0: all-suite descriptive means')
for x in aggregate:
 if x['budget']==200 and x['goal']==0 and x['stage'] in ['new_early','return_zero']:print(x)
print('max PCA2 disadvantage vs empirical Bayes:',summary['max_pca2_disadvantage_to_empirical_bayes'])
if 'physical' in summary:
 print('Pendulum:',[x for x in summary['physical'] if x['budget']==200 and x['stage'] in ['new_early','return_zero']])
 print('physics max gravity error',summary['physics_max_gravity_error_after5'])
