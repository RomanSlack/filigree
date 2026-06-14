import sys, explore
from gallery_specs import KEEPERS
names = sys.argv[1:] or list(KEEPERS)
for n in names:
    sp = dict(KEEPERS[n]); sp["name"] = n
    mi = sp.get("max_iter", 700)
    explore.promote(sp, long_edge=3840, ssaa=2, max_iter=max(mi, 600))
