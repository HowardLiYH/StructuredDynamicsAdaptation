"""Run one bounded scientific child, preserving logs and cumulative CPU (macOS/Linux)."""
import os, sys, time, resource, subprocess, json, pathlib, fcntl, math
root = pathlib.Path(__file__).resolve().parents[1]
ledger = root/'results/C2/resource_ledger.jsonl'
name, *cmd = sys.argv[1:]
env = os.environ.copy()
env.update({k:'1' for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']})
env['PYTHONPATH'] = str(root/'src')+os.pathsep+str(root/'.deps')
env['MPLCONFIGDIR'] = str(root/'.cache/matplotlib')
os.makedirs(root/'.cache', exist_ok=True)
with open('/private/tmp/research_portfolio_cpu.lock','a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    entries=[json.loads(x) for x in ledger.read_text().splitlines()] if ledger.exists() else []
    if not entries:
        ledger.write_text(json.dumps({'name':'routine_allowance','cpu_seconds':120.,'status':'charged','reason':'setup, shells, literature, editing, observer overhead; excludes separately metered scientific children'})+'\n')
        entries=[{'cpu_seconds':120.}]
    charged=sum(x['cpu_seconds'] for x in entries)
    limit=1800-charged-(0 if name.startswith(('verify','report')) else 300)
    if limit<1: raise SystemExit('CPU budget gate blocks work')
    stamp=time.strftime('%Y%m%dT%H%M%SZ',time.gmtime())
    log=root/'results/C2'/f'{stamp}_{name}.log'
    before=resource.getrusage(resource.RUSAGE_CHILDREN); start=time.monotonic()
    def constrain():
        resource.setrlimit(resource.RLIMIT_CPU,(max(1,math.floor(limit)),max(2,math.ceil(limit)+1)))
    with log.open('w') as out:
        p=subprocess.run(cmd,cwd=root,env=env,stdout=out,stderr=subprocess.STDOUT,preexec_fn=constrain)
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
    entry={'name':name,'utc':stamp,'command':cmd,'exit_code':p.returncode,'cpu_seconds':cpu,
       'wall_seconds':time.monotonic()-start,'peak_rss_bytes':after.ru_maxrss*(1 if sys.platform=='darwin' else 1024),
       'log':str(log.relative_to(root)),'charged_total':charged+cpu,'threads':1}
    with ledger.open('a') as f:f.write(json.dumps(entry)+'\n')
    print(log.read_text()[-18000:]);print(json.dumps(entry))
    raise SystemExit(p.returncode)
