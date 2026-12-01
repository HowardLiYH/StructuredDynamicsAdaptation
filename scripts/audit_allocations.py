"""Post-run resource diagnosis, no comparative evaluation or new samples."""
import pathlib,json,tracemalloc,numpy as np
from sda.identification import fit_source_basis,fit_joint_basis
p=pathlib.Path('results/C2/linear');r={};data=np.load(p/'tapes_evaluator_only.npz')
tapes=[(data[f'310101_source_{j}_Z'],data[f'310101_source_{j}_Y']) for j in range(6)]
tracemalloc.start();b,U,s,m=fit_source_basis(tapes,2);V,loss=fit_joint_basis(tapes,b,U,12)
r['source_fit_peak_bytes']=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
a=np.load(p/'evaluation_models.npz');arrays={k:a[k] for k in a.files}
tracemalloc.start();np.savez_compressed('.cache/allocation_probe.npz',**arrays)
r['serialization_peak_bytes']=tracemalloc.get_traced_memory()[1]
r['serialization_array_payload_bytes']=sum(x.nbytes for x in arrays.values());tracemalloc.stop()
r['conclusion']='Measured stages only; original global peak remains recorded. No retrospective resource pass inferred.'
pathlib.Path('results/C2/allocation_audit.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
