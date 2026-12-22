"""T528: hands inside herbal B at the detectable 10% level, T520 estimator unchanged.
Usage: t528_hands_10pct.py REPO BIBLES WORK DL OUT [control|score|all]"""
import json, random, sys
import numpy as np
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t459_hands as t
import t520_line_hands as h

F = .10
NEED, MAXNEG, ALPHA, REFUTE = 18, 1, .0025, .2
HABITS = ("o", "a", "erun", "final")
PLANTING = {"o": "oa", "a": "oa", "erun": "erun", "final": "final"}

def habit_mats(mats):
    return {"o": mats["oa"][:, :1], "a": mats["oa"][:, 1:2], "erun": mats["erun"], "final": mats["final"]}

def page_value_shift(mats, y, names):
    """Mean page value of planted pages minus the others, per habit column (calibration)."""
    m = np.zeros(len(names), bool); m[[names.index(p) for p in y]] = True
    return {q: (X[m].mean(0) - X[~m].mean(0)).tolist() for q, X in habit_mats(mats).items()}

def control(pages, classes, out, extra=(.15, .20)):
    names = sorted(pages); n = len(names)
    base = {p: h.Page(pages[p], classes) for p in names}
    M = h.mem(n, 12, h.NCTRL, 5201)
    res = {"rows": {}}
    runs = [(fam, f, False) for fam in ("oa", "erun", "final") for f in (0.0, F)]
    runs += [(fam, f, True) for fam in ("erun", "final") for f in extra]
    shifts = {}
    for fam, f, expl in runs:
        ps = {q: [] for q in HABITS}; sh = {q: [] for q in HABITS}
        for d in range(20):
            y = sorted(random.Random(520000 + d).sample(names, 12))
            objs = dict(base); rnd = random.Random(52000 + d)
            if f:
                for p in y: objs[p] = h.Page(h.PLANT[fam](pages[p], f, rnd), classes)
            mats = habit_mats(h.page_matrix(objs, names))
            m1 = np.zeros((1, n)); m1[0, [names.index(p) for p in y]] = 1
            obs, null = h.stats(m1, mats), h.stats(M, mats)
            for q in HABITS: ps[q].append(h.pval(obs[q][0], null[q]))
            if f == F: 
                for q, v in page_value_shift(h.page_matrix(objs, names), y, names).items(): sh[q].append(v)
        row = {q: {"p01": sum(a < .01 for a in v), "p05": sum(a < .05 for a in v), "median_p": sorted(v)[10], "p": v} for q, v in ps.items()}
        key = f"{fam}@{f:.2f}"; res["rows"][key] = {"planting": fam, "f": f, "exploratory": expl, "habits": row}
        if f == F: shifts[fam] = {q: np.mean(v, 0).tolist() for q, v in sh.items()}
        qs = ("o", "a") if fam == "oa" else (fam,)
        print(f"control plant {fam} f={f:.2f}{' [exploratory]' if expl else ''}: " + " | ".join(f"{q} <.01 {row[q]['p01']}/20 <.05 {row[q]['p05']}/20 med {row[q]['median_p']:.4f}" for q in qs), flush=True)
    res["page_value_shift_at_10"] = shifts
    res["pass"] = {}
    for q in HABITS:
        fam = PLANTING[q]; r0 = res["rows"][f"{fam}@0.00"]["habits"][q]; r1 = res["rows"][f"{fam}@{F:.2f}"]["habits"][q]
        # negatives are scored on the habit's own statistic, same draws with nothing planted
        res["pass"][q] = {"positive": r1["p01"] >= NEED, "negative": r0["p01"] <= MAXNEG, "p01_at_10": r1["p01"], "p01_at_0": r0["p01"]}
        res["pass"][q]["pass"] = res["pass"][q]["positive"] and res["pass"][q]["negative"]
        print(f"CONTROL {q}: {res['pass'][q]}", flush=True)
    res["rule_control_pass"] = res["pass"]["a"]["pass"]
    res["controlled"] = [q for q in HABITS if res["pass"][q]["pass"]]
    json.dump(res, open(out / "control.json", "w"), indent=1)
    return res

def score(pages, info, classes, ctrl, out):
    names = sorted(pages); hand = {p: info[p]["hand"] for p in names}; quire = {p: info[p]["quire"] for p in names}
    objs = {p: h.Page(pages[p], classes) for p in names}
    allm = h.page_matrix(objs, names); mats = habit_mats(allm)
    res = {"classes": classes, "controlled": ctrl["controlled"]}
    prim = h.two_group(mats, [i for i, p in enumerate(names) if hand[p] != "2"], 7, h.NPERM)
    res["primary"] = prim
    for q in HABITS: print("PRIMARY", q, "(controlled)" if q in ctrl["controlled"] else "(control failed; report only)", json.dumps({k: round(v, 5) for k, v in prim[q].items()}), flush=True)
    h2 = [p for p in names if hand[p] == "2"]; ii = [names.index(p) for p in h2]
    sub = {q: X[ii] for q, X in mats.items()}; yard = {}
    for qr in "DEFG":
        y = [i for i, p in enumerate(h2) if quire[p] == qr]
        yard[qr] = h.two_group(sub, y, 11, 20000)
        print(f"YARDSTICK hand 2 quire {qr} ({len(y)}/{len(h2)})", json.dumps({q: {k: round(v, 4) for k, v in yard[qr][q].items()} for q in HABITS}), flush=True)
    res["yardstick"] = yard
    res["yard_max_z"] = {q: max(yard[x][q]["z"] for x in yard) for q in HABITS}
    cq = ctrl["controlled"]
    sig = [q for q in cq if prim[q]["p"] < ALPHA]
    res["significant"] = sig
    res["beats_yardstick"] = {q: prim[q]["z"] > res["yard_max_z"][q] for q in sig}
    res["sensitivity_alpha_01_over_k"] = {"k": len(cq), "alpha": .01 / len(cq) if cq else None,
                                         "significant": [q for q in cq if prim[q]["p"] < .01 / len(cq)]}
    if not ctrl["rule_control_pass"]: res["verdict"] = "control-failed"
    elif sig and any(res["beats_yardstick"].values()): res["verdict"] = "favored"
    elif sig: res["verdict"] = "undecided (matched by quire yardstick)"
    elif cq and all(prim[q]["p"] > REFUTE for q in cq): res["verdict"] = "refuted for " + ",".join(cq) + " at >= 10%"
    else: res["verdict"] = "undecided"
    print("VERDICT", res["verdict"], flush=True)
    ex = {}
    blocks = defaultdict(list)
    for i, p in enumerate(names): blocks[(quire[p], hand[p])].append(i)
    keys = sorted(blocks); sizes = [len(blocks[b]) for b in keys]
    allsets = [c for r in range(1, len(keys)) for c in combinations(range(len(keys)), r) if sum(sizes[i] for i in c) == 12]
    Mb = np.zeros((len(allsets), len(names)))
    for r, c in enumerate(allsets):
        for i in c: Mb[r, blocks[keys[i]]] = 1
    sb = h.stats(Mb, mats)
    act = [r for r, c in enumerate(allsets) if all(hand[names[blocks[keys[i]][0]]] != "2" for i in c)][0]
    ex["block_null"] = {"blocks": {f"{a}{b}": s for (a, b), s in zip(keys, sizes)}, "relabelings": len(allsets),
                        "p": {q: float((sb[q] >= sb[q][act] - 1e-12).sum() / len(allsets)) for q in HABITS}}
    print("EXPL block null", json.dumps(ex["block_null"]), flush=True)
    f = [i for i, p in enumerate(names) if quire[p] == "F"]
    sf = {q: X[f] for q, X in mats.items()}; yf = [j for j, i in enumerate(f) if hand[names[i]] == "5"]
    am = np.zeros((70, len(f)))
    for r, c in enumerate(combinations(range(len(f)), len(yf))): am[r, list(c)] = 1
    ns = h.stats(am, sf); m1 = np.zeros((1, len(f))); m1[0, yf] = 1; o = h.stats(m1, sf)
    ex["F_5_vs_2"] = {q: {"obs": float(o[q][0]), "p": float((ns[q] >= o[q][0] - 1e-12).sum() / 70)} for q in HABITS}
    print("EXPL F hand5 vs hand2", json.dumps(ex["F_5_vs_2"]), flush=True)
    for b in ("3", "5"):
        ps = [i for i, p in enumerate(names) if hand[p] in ("2", b)]
        ex[f"2_vs_{b}"] = h.two_group({q: X[ps] for q, X in mats.items()}, [j for j, i in enumerate(ps) if hand[names[i]] == b], 13, 20000)
        print(f"EXPL 2 vs {b}", json.dumps({q: {k: round(v, 4) for k, v in ex[f'2_vs_{b}'][q].items()} for q in HABITS}), flush=True)
    sh = ctrl["page_value_shift_at_10"]; eff = {}
    maj = [i for i, p in enumerate(names) if hand[p] != "2"]; mi = ii
    cols = {"o": (mats["o"][:, 0], sh["oa"]["o"][0]), "a": (mats["a"][:, 0], sh["oa"]["a"][0]),
            "erun": (mats["erun"][:, 0], sh["erun"]["erun"][0])}
    for q, (v, planted) in cols.items():
        d = float(v[mi].mean() - v[maj].mean())
        eff[q] = {"hand2_minus_3and5": d, "planted10_shift_minority_minus_rest": planted, "f_equivalent_if_hand2_were_the_changed_group": d / planted * F}
    print("EXPL effect size (page-value difference, planted-f equivalent; sign: planted group = minority)", json.dumps(eff), flush=True)
    ex["effect"] = eff
    ex["means_by_hand"] = {hh: {q: [float(mats[q][[i for i, p in enumerate(names) if hand[p] == hh], 0].mean())] for q in ("o", "a", "erun")} for hh in "235"}
    res["exploratory"] = ex
    json.dump(res, open(out / "score.json", "w"), indent=1)
    return res

def main():
    import vx
    repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), Path(sys.argv[5])
    mode = sys.argv[6] if len(sys.argv) > 6 else "all"
    vx.setup(repo, dl); out.mkdir(parents=True, exist_ok=True)
    info = t.page_info(repo / "voynich_20261028/data/ZL3b-n.txt")
    pages = h.load_pages(repo, info)
    fin = Counter(w[-1][-1] for ls in pages.values() for w, _, _ in ls)
    classes = sorted(c for c, v in fin.items() if v / sum(fin.values()) >= .03)
    print("pages", len(pages), "lines", sum(map(len, pages.values())), "final classes", classes, flush=True)
    ctrl = None
    if mode in ("control", "all"):
        ctrl = control(pages, classes, out)
    if mode in ("score", "all"):
        ctrl = ctrl or json.load(open(out / "control.json"))
        if not ctrl["rule_control_pass"]: print("CONTROL FAILED (a, planted o-to-a at 10%); not scoring"); return
        score(pages, info, classes, ctrl, out)

if __name__ == "__main__":
    main()
