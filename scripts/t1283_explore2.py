"""Exploratory, run after the results: what the line-break reference rests on.

Usage: t1283_explore2.py OUT.json
"""
import json, random, runpy, sys
from collections import Counter
from pathlib import Path

out = Path(sys.argv[1])
sys.argv = sys.argv[:2]
c = runpy.run_path(str(Path(__file__).resolve().parent / "t1283_convention.py"), run_name="conv")


def long_z(prs, seed):
    rng = random.Random(seed)
    null = []
    for _ in range(500):
        obs, part = c["junction"](prs, rng)
        null += part
    return c["zscore"](obs, null)


def draw(need, pool, rng, repeats, fallback):
    sample = []
    for (page, last), n in sorted(need.items()):
        have = pool.get((page, last), [])
        if not have and fallback:
            have = pool.get((page, not last), [])
        if not have:
            continue
        got = rng.sample(have, min(n, len(have)))
        if repeats:
            got += [rng.choice(have) for _ in range(n - len(got))]
        sample += got
    return sample


result = {}
for name, f in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
    p = c["pairs"](c["DATA"] / f)
    gap = p["gap"]
    gpages = {x[2] for x in gap}
    breaks = [x for x in p["break"] if x[2] in gpages]
    pool = {(x[0][2], x[0][3]): x for x in c["cells_of"](breaks)}
    need = Counter((x[2], x[3]) for x in gap)
    r = {"gap_z_100000": long_z(gap, f"{name}-long-gap"),
         "break_pool_z_100000": long_z(breaks, f"{name}-long-break")}
    for label, repeats, fallback in (("repeats_only", True, False), ("other_flag_only", False, True)):
        rng = random.Random(f"{name}-break-{label}")
        zs, sizes = [], []
        for _ in range(c["NSAMP"]):
            sample = draw(need, pool, rng, repeats, fallback)
            sizes.append(len(sample))
            zs.append(c["zscore"](*c["junction"](sample, rng)))
        r[label] = {"size": sizes[0], "median": c["pct"](zs, 0.5), "p95": c["pct"](zs, 0.95)}
    result[name] = r
out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
