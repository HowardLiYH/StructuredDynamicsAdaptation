import numpy as np,tracemalloc,gc,json,pathlib
def plain_eye(n):
    a=np.zeros((n,n));idx=np.arange(n);a[idx,idx]=1.;return a
r={}
for name,f in [('numpy_eye',np.eye),('indexed_identity',plain_eye)]:
    gc.collect();tracemalloc.start()
    for i in range(30000):a=f(4)
    del a;gc.collect();r[name]=dict(zip(['current_bytes','peak_bytes'],tracemalloc.get_traced_memory()));tracemalloc.stop()
np.testing.assert_array_equal(plain_eye(4),np.eye(4))
pathlib.Path('results/C2/identity_allocation_probe.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
