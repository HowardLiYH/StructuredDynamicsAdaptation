import pickle,pathlib,tracemalloc,json,gc
from sda.memory import inventory
arms=pickle.loads(pathlib.Path('results/C2/linear/checkpoint_310101_200.pkl').read_bytes())
tracemalloc.start()
for i in range(1000):
    for arm in arms.values():inventory(arm)
before=tracemalloc.get_traced_memory();gc.collect();after=tracemalloc.get_traced_memory()
top=[str(x) for x in tracemalloc.take_snapshot().statistics('lineno')[:8]]
r={'before_gc':before,'after_gc':after,'top':top}
pathlib.Path('results/C2/inventory_allocation_probe.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
