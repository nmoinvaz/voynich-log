"""T414 part 1 for items 3 (T335 direction z) and 5 (T326 opening key) on ZL, IT2a and ZL-join. Old functions, old seeds.
T326's T310-scribe rows (context only, not in its rule) are left out.
Usage: t414_p1b.py REPO BIBLES WORK DL OUTDIR [VARIANT ...]"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t414_load as TL  # noqa: E402
import t326_opening_key as K  # noqa: E402
import t331_edge_chained as C  # noqa: E402
import t335_left_to_right as D  # noqa: E402
import t325_oddity_screen as T  # noqa: E402
from t223_solver3 import pliny  # noqa: E402


def item5(P, words):
    out = {}

    def run(name, a, b, tests=K.TESTS, s=11):
        for tn, (an, win, mw) in tests.items():
            x = K.test(a, an, win, mw, s); y = K.test(b, an, win, mw, s + 1)
            out[f"{name} | {tn}"] = dict(lines_A=x["lines"], zA=x["z"], miA=x["mi"], nullA=x["null"], lines_B=y["lines"], zB=y["z"], miB=y["mi"], nullB=y["null"],
                                         comb=(x["z"] + y["z"]) / math.sqrt(2))
    prim = {"opening -> words 3-5": K.TESTS["opening -> words 3-5"]}
    run("planted line key", K.plant_key(P["A"], K.KEY), K.plant_key(P["B"], K.KEY))
    run("weaker key (k/t only)", K.plant_key(P["A"], K.WEAK), K.plant_key(P["B"], K.WEAK), prim)
    run("Latin in the same layout", K.latin(P["A"], words, 0), K.latin(P["B"], words, 60000))
    for s in range(1, 6): run(f"openings redrawn, seed {s}", K.redrawn(P["A"], s), K.redrawn(P["B"], s + 50), prim, s)
    run("Voynich", P["A"], P["B"])
    k = "opening -> words 3-5"; pk = out[f"planted line key | {k}"]
    negs = [v for n, v in out.items() if n.endswith(k) and (n.startswith("openings redrawn") or n.startswith("Latin"))]
    nneg = sum(max(v["zA"], v["zB"]) >= K.THRESH for v in negs)
    ok = pk["zA"] >= K.THRESH and pk["zB"] >= K.THRESH and nneg <= 1; v = out[f"Voynich | {k}"]["comb"]
    return out, dict(controls=ok, negatives_at_3=nneg, n_negatives=len(negs), voynich_comb=v,
                     verdict="control-failed" if not ok else "supported (message)" if v >= K.THRESH else "refuted (no message)", passed=ok and v < K.THRESH)


def item3(P):
    out = {}
    for L in "AB":
        s = D.sep(P[L], 3); c = C.cond(P[L], 3); out[L] = dict(s, **c)
    return out


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, dl, od = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), Path(sys.argv[5])
    od.mkdir(parents=True, exist_ok=True); variants = sys.argv[6:] or ["ZL", "IT2a", "ZL-join"]; words = pliny(dl, range(20, 28))
    for var in variants:
        TL.use(var); rows = T.zl_lines(repo); hdr = T.headers(repo); P = {l: T.build(rows, l, hdr) for l in "AB"}
        fp = od / f"p1_{var}_item3.json"
        if not fp.exists():
            r = item3(P); fp.write_text(json.dumps(dict(variant=var, result=r), indent=1)); print(var, "item3", json.dumps(r), flush=True)
        fp = od / f"p1_{var}_item5.json"
        if not fp.exists():
            r, rule = item5(P, words); fp.write_text(json.dumps(dict(variant=var, result=r, rule=rule), indent=1)); print(var, "item5", json.dumps(rule), flush=True)
