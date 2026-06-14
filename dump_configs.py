import json, os
from gallery_specs import KEEPERS
os.makedirs("configs", exist_ok=True)
def jsafe(v):
    if isinstance(v, complex): return {"re": v.real, "im": v.imag}
    if isinstance(v, dict): return {k: jsafe(x) for k,x in v.items()}
    if isinstance(v, (list,tuple)): return [jsafe(x) for x in v]
    return v
for name, sp in KEEPERS.items():
    cfg = dict(name=name, bucket=sp["bucket"], aspect=sp.get("aspect",1.5),
               max_iter=sp.get("max_iter",360), escape_r=sp.get("escape_r",1e6),
               view=jsafe(sp["view"]), color=jsafe(sp["color"]),
               reproduce="python3 render_gallery.py %s  (formula in gallery_specs.py)" % name)
    with open(f"configs/{name}.json","w") as f: json.dump(cfg, f, indent=2)
print("wrote", len(KEEPERS), "configs")
