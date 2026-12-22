"""T483: how much the drift trait moves with the Python hash seed, and what fixes it.

t156_161.js adds its terms in the order of a set, so the last bits of each distance depend on PYTHONHASHSEED.
drift() ranks those distances and many of them tie, so the last bits decide the ranks.

Usage: t483_hash_seed.py REPO BIBLES WORK DL OUT            (parent: runs every seed and mode, writes OUT)
       t483_hash_seed.py REPO BIBLES WORK DL --one MODE     (one process; prints JSON)
Run without -I: isolated mode ignores PYTHONHASHSEED."""
import json, math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
RUNS = [("as is", s) for s in range(10)] + [("sorted", s) for s in range(2)] + [("fsum", s) for s in range(2)]


def js_with(keys, add):
    def js(a, b):
        na, nb = sum(a.values()), sum(b.values()); terms = []
        for k in keys(a, b):
            p, q = a[k] / na, b[k] / nb; m = (p + q) / 2
            terms.append((p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0))
        return add(terms) / 2
    return js


def add_up(xs):
    d = 0
    for x in xs: d += x
    return d


def one(mode):
    import re, random
    import mx, t177_183 as D, scorecard as SC
    from anomaly_map import headers
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]); H = headers(repo)
    if mode == "sorted": D.js = js_with(lambda a, b: sorted(set(a) | set(b)), add_up)
    if mode == "fsum": D.js = js_with(lambda a, b: set(a) | set(b), math.fsum)
    V = {L: SC.structure(L) for L in "AB"}; S = SC.control_streams(repo); out = {}
    for L in "AB":
        sk, vm = SC.skeleton(V[L]), SC.mean_len(SC.words(V[L])); T = {f"Voynich {L}": V[L]}
        for name, s in S[L].items():
            if name != "Italian": T[f"{name}, {L} layout"] = SC.wrap_into(s, sk, SC.mean_len(s[:20000]) / vm)
        for name, t in T.items(): out[name] = D.drift(SC.equal_pages(t))
    by = D.voy_pages("A"); herb = sorted([p for p in by if H[p].get("I") == "H" and len(by[p]) >= 80], key=lambda p: (int(re.match(r"f(\d+)", p)[1]), p))
    out["Herbal A, whole pages (T183)"] = D.drift([by[p] for p in herb])
    C = [D.Counter(p) for p in SC.equal_pages(V["A"])]
    d = [D.js(C[i], C[j]) for i in range(len(C)) for j in range(i + 1, len(C))]
    out["ties"] = [len(d), len({round(x, 12) for x in d})]
    print(json.dumps(out))


def parent(out):
    def go(job):
        mode, seed = job
        r = subprocess.run(["nice", "-n", "10", sys.executable, "-B", "-s", __file__, *sys.argv[1:5], "--one", mode], capture_output=True, text=True,
                           env={**os.environ, "PYTHONHASHSEED": str(seed)})
        if r.returncode: sys.exit(r.stderr[-2000:])
        return job, json.loads(r.stdout.strip().splitlines()[-1])
    with ThreadPoolExecutor(2) as ex: res = dict(ex.map(go, RUNS))
    asis = [res[j] for j in RUNS if j[0] == "as is"]; md = ["| Text | rho, 10 hash seeds: least and most | Range | p, least and most | Sorted, seeds 0-1 | fsum, seeds 0-1 |", "|---|---|---:|---|---|---|"]
    for k in asis[0]:
        if k == "ties": continue
        r = [x[k][0] for x in asis]; cell = lambda m: " / ".join(f"{res[j][k][0]:+.5f}" for j in RUNS if j[0] == m)
        q = [x[k][1] for x in asis]
        md.append(f"| {k} | {min(r):+.5f} / {max(r):+.5f} | {max(r) - min(r):.5f} | {min(q):.3f} / {max(q):.3f} | {cell('sorted')} | {cell('fsum')} |")
    n, u = asis[0]["ties"]; md += ["", f"Voynich A at 80 words a page: {n:,} page pairs share {u:,} distinct distances, so ranks among ties rest on the last bits."]
    Path(out).write_text("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    one(sys.argv[6]) if sys.argv[5] == "--one" else parent(sys.argv[5])
