"""T496: hands inside one Currier language. Usage: t496_hands_in_B.py REPO BIBLES WORK DL OUT [control|score|all]"""
import json, math, random, sys
import numpy as np
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t459_hands as t

NPERM, NCTRL, ALPHA = 100000, 20000, .005

def herbal_b(text, info):
    return {p: w for p, w in text.items()
            if info[p]["section"] == "H" and info[p]["language"] == "B" and info[p]["hand"] in ("2", "3", "5")}

class Test:
    """Pages in fixed order; stats for 0/1 membership matrices (rows = relabelings, 1 = group y)."""
    def __init__(self, pages):
        self.names = sorted(pages)
        self.n = len(self.names)
        self.set(pages)

    def set(self, pages):
        ws = [pages[p] for p in self.names]
        gl = [Counter(g for w in x for g in w) for x in ws]
        tot = [sum(c.values()) for c in gl]
        self.rate = np.array([[c["o"] / n, c["a"] / n] for c, n in zip(gl, tot)])
        bg = [t.bigrams(x) for x in ws]
        D = np.zeros((self.n, self.n))
        for i in range(self.n):
            for j in range(i + 1, self.n): D[i, j] = D[j, i] = t.jsd(bg[i], bg[j])
        self.D = D

    def freq(self, M):
        ny = M.sum(1); nx = self.n - ny
        s = np.zeros(len(M))
        for k in range(2):
            r = self.rate[:, k]
            my = M @ r / ny; mx = (1 - M) @ r / nx
            vy = (M @ r ** 2 - ny * my ** 2) / (ny - 1); vx_ = ((1 - M) @ r ** 2 - nx * mx ** 2) / (nx - 1)
            s += (my - mx) ** 2 / (vy / ny + vx_ / nx + 1e-300)
        return s

    def bigram(self, M):
        ny = M.sum(1); nx = self.n - ny
        MD = M @ self.D
        wy = (MD * M).sum(1) / (ny * (ny - 1))
        N = 1 - M
        wx = ((N @ self.D) * N).sum(1) / (nx * (nx - 1))
        cross = (MD * N).sum(1) / (nx * ny)
        return cross - (wy + wx) / 2

    def stats(self, M):
        return {"freq": self.freq(M), "bigram": self.bigram(M)}

def memberships(n, k, draws, seed):
    rnd = np.random.default_rng(seed)
    out = np.zeros((draws, n))
    idx = np.argsort(rnd.random((draws, n)), axis=1)[:, :k]
    np.put_along_axis(out, idx, 1.0, axis=1)
    return out

def null_stats(test, k, draws, seed):
    res = {"freq": [], "bigram": []}
    for c in range(0, draws, 20000):
        M = memberships(test.n, k, min(20000, draws - c), seed + c)
        s = test.stats(M)
        for key in res: res[key].append(s[key])
    return {key: np.concatenate(v) for key, v in res.items()}

def pval(obs, null):
    return float((1 + (null >= obs - 1e-12).sum()) / (len(null) + 1))

def score_labels(test, y_idx, null):
    m = np.zeros((1, test.n)); m[0, list(y_idx)] = 1
    obs = {k: float(v[0]) for k, v in test.stats(m).items()}
    return obs, {k: pval(obs[k], null[k]) for k in obs}

def plant(pages, f, rnd, who):
    return {p: [["a" if g == "o" and rnd.random() < f else g for g in w] for w in ws] if p in who else ws
            for p, ws in pages.items()}

def control(pages, out):
    base = Test(pages)
    names, k = base.names, 12
    null = null_stats(base, k, NCTRL, 496)
    rows = []
    for f in (0.0, 0.01, 0.02, 0.05, 0.10, 0.20):
        pf, pb, det, dfq, dbg = [], [], 0, 0, 0
        for d in range(20):
            rnd = random.Random(496000 + d)
            y = set(rnd.sample(names, k))
            tt = Test(plant(pages, f, random.Random(49600 + d), y)) if f else base
            _, p = score_labels(tt, [names.index(q) for q in y], null)
            pf.append(p["freq"]); pb.append(p["bigram"])
            det += min(p.values()) < ALPHA; dfq += p["freq"] < .01; dbg += p["bigram"] < .01
        rows.append({"f": f, "detected_rule": det, "freq_p01": dfq, "bigram_p01": dbg,
                     "below_05": sum(min(a, b) < .05 for a, b in zip(pf, pb)),
                     "median_p_freq": sorted(pf)[10], "median_p_bigram": sorted(pb)[10], "p_freq": pf, "p_bigram": pb})
        r = rows[-1]
        print(f"control f={f:.2f}: rule {r['detected_rule']}/20 | freq p<.01 {dfq}/20 | bigram p<.01 {dbg}/20 | "
              f"median p freq {r['median_p_freq']:.4f} bigram {r['median_p_bigram']:.4f}", flush=True)
    r5 = next(r for r in rows if r["f"] == .05); r0 = rows[0]
    res = {"rows": rows, "positive_pass": r5["detected_rule"] >= 16,
           "negative_pass": r0["detected_rule"] <= 1 and r0["below_05"] <= 2}
    res["pass"] = res["positive_pass"] and res["negative_pass"]
    print("control positive pass:", res["positive_pass"], "negative pass:", res["negative_pass"], flush=True)
    json.dump(res, open(out / "control.json", "w"))
    return res

def score(pages, info, out):
    test = Test(pages); names = test.names
    hand = {p: info[p]["hand"] for p in names}; quire = {p: info[p]["quire"] for p in names}
    res = {"pages": test.n, "by_hand": dict(Counter(hand.values()))}
    def run(label, y_names, idx_pool=None):
        sub = names if idx_pool is None else idx_pool
        tt = test if idx_pool is None else Test({p: pages[p] for p in sub})
        y = [tt.names.index(p) for p in y_names]
        null = null_stats(tt, len(y), NPERM, 7)
        obs, p = score_labels(tt, y, null)
        z = {k: (obs[k] - null[k].mean()) / null[k].std() for k in obs}
        r = {"n_y": len(y), "n": tt.n, "obs": obs, "p": p, "z": z}
        print(label, json.dumps({"n": f"{len(y)}/{tt.n}", "obs": {k: round(v, 5) for k, v in obs.items()},
                                 "p": p, "z": {k: round(v, 2) for k, v in z.items()}}), flush=True)
        return r
    res["primary"] = run("PRIMARY hand 3+5 vs 2", [p for p in names if hand[p] != "2"])
    h2 = [p for p in names if hand[p] == "2"]
    yard = {}
    for q in "DEFG":
        sub = {p: pages[p] for p in h2}
        tt = Test(sub); y = [tt.names.index(p) for p in h2 if quire[p] == q]
        null = null_stats(tt, len(y), 20000, 11)
        obs, p = score_labels(tt, y, null)
        yard[q] = {"n_y": len(y), "n": tt.n, "p": p, "z": {k: (obs[k] - null[k].mean()) / null[k].std() for k in obs}}
        print(f"YARDSTICK hand 2 quire {q} vs rest of hand 2 ({len(y)}/{tt.n})", json.dumps({"p": p, "z": {k: round(v, 2) for k, v in yard[q]['z'].items()}}), flush=True)
    res["yardstick"] = yard
    res["yard_max_z"] = {k: max(v["z"][k] for v in yard.values()) for k in ("freq", "bigram")}
    pr = res["primary"]
    sig = {k for k in pr["p"] if pr["p"][k] < ALPHA}
    res["significant"] = sorted(sig)
    res["beats_yardstick"] = {k: pr["z"][k] > res["yard_max_z"][k] for k in sig}
    if sig and all(res["beats_yardstick"].values()): res["verdict"] = "favored"
    elif sig: res["verdict"] = "undecided (matched by quire yardstick)"
    elif all(v > .2 for v in pr["p"].values()): res["verdict"] = "refuted"
    else: res["verdict"] = "undecided"
    print("VERDICT", res["verdict"], flush=True)
    res["exploratory"] = {}
    f = [p for p in names if quire[p] == "F"]
    sub = {p: pages[p] for p in f}; tt = Test(sub); y = [tt.names.index(p) for p in f if hand[p] == "5"]
    from itertools import combinations
    allm = np.zeros((70, tt.n))
    for i, c in enumerate(combinations(range(tt.n), len(y))): allm[i, list(c)] = 1
    ns = tt.stats(allm); m = np.zeros((1, tt.n)); m[0, y] = 1; o = tt.stats(m)
    res["exploratory"]["F_5_vs_2"] = {"relabelings": 70, "obs": {k: float(o[k][0]) for k in o},
        "p": {k: float((ns[k] >= o[k][0] - 1e-12).sum() / 70) for k in o}}
    print("EXPL F hand5 vs hand2", json.dumps(res["exploratory"]["F_5_vs_2"]), flush=True)
    for a, b in (("2", "3"), ("2", "5")):
        ps = [p for p in names if hand[p] in (a, b)]
        res["exploratory"][f"{a}_vs_{b}"] = run(f"EXPL hand {b} vs {a}", [p for p in ps if hand[p] == b], ps)
    rates = {}
    for h in "235":
        r = np.array([test.rate[test.names.index(p)] for p in names if hand[p] == h])
        rates[h] = {"n": len(r), "o_mean": float(r[:, 0].mean()), "a_mean": float(r[:, 1].mean())}
    res["exploratory"]["rates"] = rates
    print("EXPL rates", json.dumps(rates), flush=True)
    json.dump(res, open(out / "score.json", "w"), indent=1)
    return res

def main():
    import vx
    repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), Path(sys.argv[5])
    mode = sys.argv[6] if len(sys.argv) > 6 else "all"
    vx.setup(repo, dl); out.mkdir(parents=True, exist_ok=True)
    info, text = t.page_info(repo / "voynich_20261028/data/ZL3b-n.txt"), t.load(repo)
    pages = herbal_b(text, info)
    print("pages", len(pages), dict(Counter(info[p]["hand"] for p in pages)), flush=True)
    if mode in ("control", "all"):
        c = control(pages, out)
        if mode == "all" and not c["pass"]:
            print("CONTROL FAILED; not scoring"); return
    if mode in ("score", "all"):
        score(pages, info, out)

if __name__ == "__main__":
    main()
