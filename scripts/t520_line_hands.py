"""T520: hand habits at line level in herbal B. Usage: t520_line_hands.py REPO BIBLES WORK DL OUT [control|score|all]"""
import json, random, sys
import numpy as np
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t459_hands as t
import t496_hands_in_B as t496
from t130_133 import zl_lines

NPERM, NCTRL, ALPHA, MINN = 100000, 20000, .005, 20
FAMILIES = ("oa", "erun", "final")

def load_pages(repo, info):
    out = defaultdict(list)
    for lg, p, w, st, en in zl_lines(repo):
        if lg == "B" and info[p]["section"] == "H" and info[p]["hand"] in ("2", "3", "5"):
            out[p].append((w, st, en))
    return dict(out)

def bounds(n, i):
    return 0 if i == 0 else (2 if i == n - 1 else 1)

def agg_oa(lines):
    a = defaultdict(lambda: [0, 0, 0])
    for w, st, en in lines:
        for wi, word in enumerate(w):
            wp, g = bounds(len(w), wi), ["^"] + word + ["$"]
            for k in range(1, len(g) - 1):
                c = a[(int(st), wp, bounds(len(word), k - 1), g[k - 1], g[k + 1])]
                c[0] += 1; c[1] += g[k] == "o"; c[2] += g[k] == "a"
    return a

def agg_slot(lines):
    a = defaultdict(lambda: [0, 0])
    for w, st, en in lines:
        for wi, word in enumerate(w):
            wp, g = bounds(len(w), wi), ["^"] + word + ["$"]
            for k in range(1, len(g) - 1):
                if g[k] in ("o", "a"):
                    c = a[(int(st), wp, bounds(len(word), k - 1), g[k - 1], g[k + 1])]
                    c[0] += 1; c[1] += g[k] == "a"
    return a

def agg_erun(lines):
    a = defaultdict(lambda: [0, 0])
    for w, st, en in lines:
        for word in w:
            g, i = ["^"] + word + ["$"], 1
            while i < len(g) - 1:
                if g[i] == "e":
                    j = i
                    while g[j + 1] == "e": j += 1
                    c = a[(g[i - 1], g[j + 1])]; c[0] += 1; c[1] += j - i + 1; i = j
                i += 1
    return a

def agg_final(lines, classes):
    a = defaultdict(lambda: [0] * (1 + len(classes)))
    for w, st, en in lines:
        word = w[-1]; c = a[(int(en), word[-2] if len(word) > 1 else "^")]
        c[0] += 1
        if word[-1] in classes: c[1 + classes.index(word[-1])] += 1
    return a

_L4 = (lambda k: k, lambda k: (k[3], k[4]), lambda k: (k[3],), lambda k: ())
LEVELS = {"oa": _L4, "slot": _L4,
          "erun": (lambda k: k, lambda k: ()),
          "final": (lambda k: k, lambda k: (k[1],), lambda k: ())}

def collapse(agg, f):
    out = {}
    for k, v in agg.items():
        c = out.setdefault(f(k), [0] * len(v))
        for i, x in enumerate(v): c[i] += x
    return out

def values(aggs, fam):
    """aggs: {page: agg dict}. Returns {page: array of residual page values} with the page left out of its baseline."""
    lv = LEVELS[fam]
    tot = [collapse_all(aggs, f) for f in lv]
    res = {}
    for p, ag in aggs.items():
        own = [collapse(ag, f) for f in lv]
        nh = len(next(iter(ag.values()))) - 1 if ag else 1
        r, n = np.zeros(nh), sum(v[0] for v in ag.values())
        for k, v in ag.items():
            for L, f in enumerate(lv):
                kk = f(k)
                base = tot[L][kk]; o = own[L][kk]
                cn = base[0] - o[0]
                if cn >= MINN or L == len(lv) - 1:
                    r += np.array(v[1:]) - v[0] * (np.array(base[1:]) - np.array(o[1:])) / max(cn, 1)
                    break
        res[p] = r / max(n, 1)
    return res

def collapse_all(aggs, f):
    out = {}
    for ag in aggs.values():
        for k, v in ag.items():
            c = out.setdefault(f(k), [0] * len(v))
            for i, x in enumerate(v): c[i] += x
    return out

class Page:
    def __init__(self, lines, classes):
        self.oa, self.sl, self.er, self.fi = agg_oa(lines), agg_slot(lines), agg_erun(lines), agg_final(lines, classes)
        g = Counter(x for w, _, _ in lines for ww in w for x in ww); n = sum(g.values())
        self.raw = np.array([g["o"] / n, g["a"] / n])

def page_matrix(objs, names):
    """Per-family page value matrices, rows in `names` order."""
    out = {}
    for fam, attr in (("oa", "oa"), ("slot", "sl"), ("erun", "er"), ("final", "fi")):
        v = values({p: getattr(objs[p], attr) for p in names}, fam)
        out[fam] = np.array([v[p] for p in names])
    out["oa"] = out["oa"][:, :2]
    out["aonly"] = out["oa"][:, 1:2]
    out["raw"] = np.array([objs[p].raw for p in names])
    return out

def welch2(M, X):
    """Sum over columns of squared Welch t between M=1 rows and the rest. M: draws x n; X: n x k."""
    ny = M.sum(1)[:, None]; N = 1 - M; nx = N.sum(1)[:, None]
    s = 0
    for j in range(X.shape[1]):
        r = X[:, j]
        my = (M @ r)[:, None] / ny; mx = (N @ r)[:, None] / nx
        vy = ((M @ r ** 2)[:, None] - ny * my ** 2) / (ny - 1); vx = ((N @ r ** 2)[:, None] - nx * mx ** 2) / (nx - 1)
        s = s + ((my - mx) ** 2 / (vy / ny + vx / nx + 1e-300))[:, 0]
    return s

def stats(M, mats):
    return {k: welch2(M, X) for k, X in mats.items()}

def pval(obs, null):
    return float((1 + (null >= obs - 1e-12).sum()) / (len(null) + 1))

def mem(n, k, draws, seed):
    return t496.memberships(n, k, draws, seed)

def plant_oa(lines, f, rnd):
    return [([[("a" if g == "o" and rnd.random() < f else g) for g in word] for word in w], st, en) for w, st, en in lines]

def plant_erun(lines, f, rnd):
    out = []
    for w, st, en in lines:
        nw = []
        for word in w:
            x = []
            for i, g in enumerate(word):
                x.append(g)
                if g == "e" and (i + 1 == len(word) or word[i + 1] != "e") and rnd.random() < f: x.append("e")
            nw.append(x)
        out.append((nw, st, en))
    return out

def plant_final(lines, f, rnd):
    out = []
    for w, st, en in lines:
        w = [list(x) for x in w]
        if w[-1][-1] != "m" and rnd.random() < f: w[-1][-1] = "m"
        out.append((w, st, en))
    return out

PLANT = {"oa": plant_oa, "erun": plant_erun, "final": plant_final}

def control(pages, classes, out):
    names = sorted(pages); n = len(names); k = 12
    base = {p: Page(pages[p], classes) for p in names}
    M = mem(n, k, NCTRL, 5201)
    res = {}
    for fam in FAMILIES:
        rows = []
        for f in (0.0, .01, .02, .05, .10, .20):
            ps = []
            for d in range(20):
                y = sorted(random.Random(520000 + d).sample(names, k))
                objs = dict(base); rnd = random.Random(52000 + d)
                if f:
                    for p in y: objs[p] = Page(PLANT[fam](pages[p], f, rnd), classes)
                mats = page_matrix(objs, names)
                m1 = np.zeros((1, n)); m1[0, [names.index(p) for p in y]] = 1
                obs, null = stats(m1, mats), stats(M, mats)
                ps.append({q: pval(obs[q][0], null[q]) for q in mats})
            row = {"f": f}
            for q in ps[0]:
                v = [x[q] for x in ps]
                row[q] = {"p01": sum(a < .01 for a in v), "p05": sum(a < .05 for a in v), "median_p": sorted(v)[10], "p": v}
            rows.append(row)
            print(f"control {fam} f={f:.2f}: " + " | ".join(f"{q} <.01 {row[q]['p01']}/20 <.05 {row[q]['p05']}/20 med {row[q]['median_p']:.4f}" for q in (("oa", "aonly", "slot", "raw") if fam == "oa" else (fam,))), flush=True)
        r5 = next(r for r in rows if r["f"] == .05)[fam]; r0 = rows[0][fam]
        res[fam] = {"rows": rows, "positive_pass": r5["p01"] >= 16, "negative_pass": r0["p01"] <= 1 and r0["p05"] <= 2}
        res[fam]["pass"] = res[fam]["positive_pass"] and res[fam]["negative_pass"]
        print(f"control {fam}: positive {res[fam]['positive_pass']} negative {res[fam]['negative_pass']}", flush=True)
    res["pass"] = res["oa"]["pass"]
    json.dump(res, open(out / "control.json", "w"))
    return res

def zs(obs, null): return float((obs - null.mean()) / null.std())

def two_group(mats, y, seed, draws):
    n = next(iter(mats.values())).shape[0]
    m1 = np.zeros((1, n)); m1[0, y] = 1
    obs = stats(m1, mats)
    null = {q: [] for q in mats}
    for c in range(0, draws, 20000):
        s = stats(mem(n, len(y), min(20000, draws - c), seed + c), mats)
        for q in null: null[q].append(s[q])
    null = {q: np.concatenate(v) for q, v in null.items()}
    return {q: {"obs": float(obs[q][0]), "p": pval(obs[q][0], null[q]), "z": zs(obs[q][0], null[q])} for q in mats}

def score(pages, info, classes, ctrl, out):
    names = sorted(pages); hand = {p: info[p]["hand"] for p in names}; quire = {p: info[p]["quire"] for p in names}
    objs = {p: Page(pages[p], classes) for p in names}
    mats = page_matrix(objs, names)
    fams = ("oa", "erun", "final", "raw")
    res = {"classes": classes}
    prim = two_group({q: mats[q] for q in fams}, [i for i, p in enumerate(names) if hand[p] != "2"], 7, NPERM)
    res["primary"] = prim
    for q in fams: print("PRIMARY", q, json.dumps({k: round(v, 5) for k, v in prim[q].items()}), flush=True)
    h2 = [p for p in names if hand[p] == "2"]; ii = [names.index(p) for p in h2]
    sub = {q: mats[q][ii] for q in fams}; yard = {}
    for qr in "DEFG":
        y = [i for i, p in enumerate(h2) if quire[p] == qr]
        yard[qr] = two_group(sub, y, 11, 20000)
        print(f"YARDSTICK hand 2 quire {qr} ({len(y)}/{len(h2)})", json.dumps({q: {k: round(v, 4) for k, v in yard[qr][q].items()} for q in fams}), flush=True)
    res["yardstick"] = yard
    res["yard_max_z"] = {q: max(yard[x][q]["z"] for x in yard) for q in fams}
    ok = {q: ctrl[q]["pass"] for q in FAMILIES}
    res["controlled"] = sorted(q for q in FAMILIES if ok[q])
    sig = [q for q in res["controlled"] if prim[q]["p"] < ALPHA]
    res["significant"] = sig
    res["beats_yardstick"] = {q: prim[q]["z"] > res["yard_max_z"][q] for q in sig}
    if sig and any(res["beats_yardstick"].values()): res["verdict"] = "favored"
    elif sig: res["verdict"] = "undecided (matched by quire yardstick)"
    elif res["controlled"] and all(prim[q]["p"] > .2 for q in res["controlled"]): res["verdict"] = "refuted" + ("" if len(res["controlled"]) == 3 else f" for {res['controlled']} only")
    else: res["verdict"] = "undecided"
    print("VERDICT", res["verdict"], flush=True)
    blocks = defaultdict(list)
    for i, p in enumerate(names): blocks[(quire[p], hand[p])].append(i)
    keys = sorted(blocks); sizes = [len(blocks[b]) for b in keys]; ex = {}
    allsets = [c for r in range(1, len(keys)) for c in combinations(range(len(keys)), r) if sum(sizes[i] for i in c) == 12]
    Mb = np.zeros((len(allsets), len(names)))
    for r, c in enumerate(allsets):
        for i in c: Mb[r, blocks[keys[i]]] = 1
    sb = stats(Mb, {q: mats[q] for q in fams})
    act = [r for r, c in enumerate(allsets) if all(hand[names[blocks[keys[i]][0]]] != "2" for i in c)][0]
    ex["block_null"] = {"blocks": {f"{a}{b}": s for (a, b), s in zip(keys, sizes)}, "relabelings": len(allsets),
                        "p": {q: float((sb[q] >= sb[q][act] - 1e-12).sum() / len(allsets)) for q in fams}}
    print("EXPL block null", json.dumps(ex["block_null"]), flush=True)
    f = [i for i, p in enumerate(names) if quire[p] == "F"]
    sf = {q: mats[q][f] for q in fams}
    yf = [j for j, i in enumerate(f) if hand[names[i]] == "5"]
    allm = np.zeros((70, len(f)))
    for r, c in enumerate(combinations(range(len(f)), len(yf))): allm[r, list(c)] = 1
    ns = stats(allm, sf); m1 = np.zeros((1, len(f))); m1[0, yf] = 1; o = stats(m1, sf)
    ex["F_5_vs_2"] = {q: {"obs": float(o[q][0]), "p": float((ns[q] >= o[q][0] - 1e-12).sum() / 70)} for q in fams}
    print("EXPL F hand5 vs hand2", json.dumps(ex["F_5_vs_2"]), flush=True)
    for b in ("3", "5"):
        ps = [i for i, p in enumerate(names) if hand[p] in ("2", b)]
        ex[f"2_vs_{b}"] = two_group({q: mats[q][ps] for q in fams}, [j for j, i in enumerate(ps) if hand[names[i]] == b], 13, 20000)
        print(f"EXPL 2 vs {b}", json.dumps({q: {k: round(v, 4) for k, v in ex[f'2_vs_{b}'][q].items()} for q in fams}), flush=True)
    cols = {"o": mats["oa"][:, 0], "a": mats["oa"][:, 1], "erun": mats["erun"][:, 0]}
    for j, c in enumerate(classes): cols["final_" + c] = mats["final"][:, j]
    ex["means_by_hand"] = {h: {c: [float(v[[i for i, p in enumerate(names) if hand[p] == h]].mean()), float(v.std(ddof=1))] for c, v in cols.items()} for h in "235"}
    print("EXPL page-value means by hand (mean, all-page sd)", json.dumps({h: {c: [round(a, 4), round(b, 4)] for c, (a, b) in d.items()} for h, d in ex["means_by_hand"].items()}), flush=True)
    res["exploratory"] = ex
    json.dump(res, open(out / "score.json", "w"), indent=1)
    return res

def main():
    import vx
    repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), Path(sys.argv[5])
    mode = sys.argv[6] if len(sys.argv) > 6 else "all"
    vx.setup(repo, dl); out.mkdir(parents=True, exist_ok=True)
    info = t.page_info(repo / "voynich_20261028/data/ZL3b-n.txt")
    pages = load_pages(repo, info)
    fin = Counter(w[-1][-1] for ls in pages.values() for w, _, _ in ls)
    tot = sum(fin.values()); classes = sorted(c for c, v in fin.items() if v / tot >= .03)
    print("pages", len(pages), "lines", sum(map(len, pages.values())), "final classes", classes, flush=True)
    ctrl = None
    if mode in ("control", "all"):
        ctrl = control(pages, classes, out)
        if not ctrl["pass"]:
            print("CONTROL FAILED; not scoring"); return
    if mode in ("score", "all"):
        ctrl = ctrl or json.load(open(out / "control.json"))
        if not ctrl["pass"]: print("CONTROL FAILED; not scoring"); return
        score(pages, info, classes, ctrl, out)

if __name__ == "__main__":
    main()
