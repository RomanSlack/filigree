"""Render all keepers to 4K in parallel (one single-threaded process per image)."""
import os
import time
from multiprocessing import Pool

os.environ.setdefault("OMP_NUM_THREADS", "1")  # keep each worker single-threaded


def work(name):
    import explore
    from gallery_specs import KEEPERS
    t0 = time.time()
    sp = dict(KEEPERS[name]); sp["name"] = name
    mi = min(sp.get("max_iter", 360), 400)   # cap for speed; plenty for these crops
    path, sz = explore.promote(sp, long_edge=3840, ssaa=2, max_iter=mi)
    return name, sz, round(time.time() - t0, 1)


if __name__ == "__main__":
    import sys
    from gallery_specs import KEEPERS
    names = sys.argv[1:] or list(KEEPERS)
    with Pool(processes=min(10, len(names))) as pool:
        for name, sz, dt in pool.imap_unordered(work, names):
            print(f"DONE {name:16s} {sz}  {dt}s", flush=True)
    print("all done", flush=True)
