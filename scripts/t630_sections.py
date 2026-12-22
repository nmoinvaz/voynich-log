"""T630: lag 1-4 same-opening O/E per language and illustration section, with shuffle and chain 95% bands.
Usage: python3 -I -B t630_sections.py REPO BIBLES WORK DL OUTDIR L   (writes sections_L.json; same seeds as the run stage)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t630_alternation as W  # noqa: E402  (sets the T630 seeds)
T = W.T; np = T.np; O = T.O

L = sys.argv[7] if len(sys.argv) > 7 else sys.argv[6]
D = T.Data(O.load(L))
sh = T.shuffles(D, T.NSHUF, np.random.default_rng(T.SEED_SHUF))
r = T.chain_test(D, D.fg, T.SEED_CHAIN); gen = r["gen"]
panels = {"all": None, **{("rest" if g == -1 else D.secs[g]): g for g in D.groups}}
res = {}
for name, g in panels.items():
    ks = T.LAGS
    ob = [T.oe(D, D.fg, k, g) for k in ks]
    s = np.array([[T.oe(D, f, k, g) for k in ks] for f in sh])
    c = np.array([[T.oe(D, f, k, g) for k in ks] for f in gen])
    n = [int(len(D.idx[k]) if g is None else (D.grp[D.idx[k] + k] == g).sum()) for k in ks]
    res[name] = dict(pairs=n, obs=ob, shuffle_lo=np.percentile(s, 2.5, 0).tolist(), shuffle_hi=np.percentile(s, 97.5, 0).tolist(),
                     chain_lo=np.percentile(c, 2.5, 0).tolist(), chain_hi=np.percentile(c, 97.5, 0).tolist(), chain_p95=np.percentile(c, 95, 0).tolist())
    print(L, name, n[1], [round(x, 3) for x in ob], flush=True)
(T.OUT / f"sections_{L}.json").write_text(json.dumps(res, indent=1) + "\n")
