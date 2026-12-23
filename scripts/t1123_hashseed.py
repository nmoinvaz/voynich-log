"""T1123: does drift rho follow Python's hash seed? Recomputes drift for T452's Base texts in fresh processes.
Usage: t1123_hashseed.py, from anywhere. Writes results/t1123/hashseed.csv and hashseed.md."""
import csv, json, math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

root = Path(__file__).resolve().parent.parent
out = root / "results/t1123"
home = Path.home()
repo, dl = home / "Source/voynich-research", home / "Source/voynich-log/dl"
SEEDS = 20
KEYS = [f"{t}/{L}" for t in ("Voynich", "Bible", "Pliny", "Timm") for L in "AB"]


def child(mode):
    sys.argv = ["x", str(repo), str(dl / "bible"), "/tmp", str(dl)]
    sys.path.insert(0, str(root / "scripts"))
    import mx
    mx.setup(repo, dl)
    import t452_mix as M, t177_183
    if mode == "sorted":
        def js(a, b):
            na, nb = sum(a.values()), sum(b.values()); d = 0
            for k in sorted(set(a) | set(b)):
                p, q = a[k] / na, b[k] / nb; m = (p + q) / 2
                d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
            return d / 2
        t177_183.js = js
    ctx = M.load(str(dl / "bible")); V = {L: M.SC.structure(L) for L in "AB"}; lay = M.layouts(V)
    pl = M.T448.pliny(dl); tm = [tuple(M.vx.glyphs(w)) for w in M.vx.timm()]
    res = {}
    for name in ("Voynich", "Bible", "Pliny", "Timm"):
        s = None if name == "Voynich" else M.stream_of(name, None, pl, tm, 452, ctx)
        for L in "AB":
            T = V[L] if s is None else M.pour(s, L, lay, name)
            res[f"{name}/{L}"] = t177_183.drift(M.SC.equal_pages(T))
    print(json.dumps(res))


def spawn(job):
    mode, seed = job
    env = {"PATH": os.environ["PATH"], "PYTHONHASHSEED": str(seed)}
    p = subprocess.run(["nice", "-n", "10", sys.executable, "-s", "-P", "-B", __file__, mode], env=env, capture_output=True, text=True)
    if p.returncode: sys.exit(p.stderr)
    return mode, seed, json.loads(p.stdout)


def main():
    jobs = [("committed", s) for s in range(SEEDS)] + [("committed", 0)] + [("sorted", s) for s in range(5)]
    with ThreadPoolExecutor(2) as ex: got = list(ex.map(spawn, jobs))
    with open(out / "hashseed.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["mode", "hash_seed", "text", "rho", "p"])
        for mode, seed, r in got: w.writerows([mode, seed, k, *r[k]] for k in KEYS)
    old = json.loads((root / "results/t452/cache_452_Base.json").read_text())
    new = json.loads((out / "replay/cache_452_Base.json").read_text())
    at = lambda d, k: d[k.split("/")[0]][k.split("/")[1]]["drift"]
    md = [f"Same hash seed twice gives the same values: {got[0][2] == got[SEEDS][2]}", "",
          "| Text/layout | T452 rho | Replay rho | Min of 20 seeds | Max of 20 seeds | Distinct | Distinct with sorted keys (5 seeds) | p values seen |",
          "|---|---:|---:|---:|---:|---:|---:|---|"]
    for k in KEYS:
        v = [r[k][0] for m, _, r in got[:SEEDS]]; srt = {r[k][0] for m, _, r in got if m == "sorted"}
        ps = sorted({r[k][1] for _, _, r in got} | {at(old, k)[1], at(new, k)[1]})
        md.append(f"| {k} | {at(old, k)[0]:.6f} | {at(new, k)[0]:.6f} | {min(v):.6f} | {max(v):.6f} | {len(set(v))} | {len(srt)} "
                  f"| {', '.join(f'{p:.4f}' for p in ps)} |")
    (out / "hashseed.md").write_text("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    child(sys.argv[1]) if len(sys.argv) > 1 else main()
