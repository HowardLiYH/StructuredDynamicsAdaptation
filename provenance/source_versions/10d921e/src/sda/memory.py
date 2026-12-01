import numpy as np, sys, pickle

def inventory(obj):
    """Reachable Python heap and unique ndarray buffers, including dict metadata.
    CPython getsizeof is exact for reported objects, not allocator/process RSS.
    Shared references counted once; callers inventory each arm in isolation.
    """
    seen=set();buffers=set();payload=0;heap=0
    def walk(x):
        nonlocal payload,heap
        if id(x) in seen:return
        seen.add(id(x));heap+=sys.getsizeof(x)
        if isinstance(x,np.ndarray):
            base=x
            while isinstance(base.base,np.ndarray):base=base.base
            if id(base) not in buffers:buffers.add(id(base));payload+=base.nbytes
            if base is not x:walk(base)
        elif isinstance(x,dict):
            for k,v in x.items():walk(k);walk(v)
        elif isinstance(x,(tuple,list)):
            for v in x:walk(v)
        elif hasattr(x,'__dict__'):walk(vars(x))
    walk(obj)
    return {'ndarray_bytes':int(payload),'reachable_heap_bytes':int(heap),'checkpoint_bytes':len(pickle.dumps(obj,protocol=5))}
