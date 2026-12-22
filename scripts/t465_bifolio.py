"""T465: hand test by bifolio inside mixed quires. Usage: t465_bifolio.py REPO BIBLES WORK DL OUT [describe|run]"""
import json, math, random, re, sys
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t459_hands as t

MIXED = ["D", "E", "F", "G", "H", "Q"]

def leaf(p):
    return int(re.match(r"f(\d+)", p)[1])

def bifolios(text, info, quires=MIXED):
    """{quire: {(a, b): [pages]}}; leaf f pairs with min+max-f over the quire's folio numbers."""
    out = {}
    for q in quires:
        ps = [p for p in info if info[p]["quire"] == q]
        lo, hi = min(map(leaf, ps)), max(map(leaf, ps))
        d = defaultdict(list)
        for p in ps:
            if p in text:
                a = leaf(p); d[tuple(sorted((a, lo + hi - a)))].append(p)
        out[q] = dict(d)
    return out

def block_hand(pages, info):
    c = Counter(info[p]["hand"] for p in pages)
    return c.most_common(1)[0][0], len(c) > 1

def layout(text, info):
    """Per quire: list of (bifolio, pages, hand); only hands with >= 3 pages in the quire's mixed set stay."""
    lay = {}
    for q, bs in bifolios(text, info).items():
        rows = [(b, sorted(ps), *block_hand(ps, info)) for b, ps in sorted(bs.items())]
        lay[q] = rows
    return lay

class Quire:
    """One quire as a Design over bifolio blocks; stat() is the T459 statistic on that quire only."""
    def __init__(self, texts, labels, feature=t.bigrams):
        pages = {p: w for b in texts for p, w in b.items()}
        self.pages = pages
        key = {}
        blk = {}
        for i, (b, lab) in enumerate(zip(texts, labels)):
            for p in b: key[p] = lab; blk[p] = i
        self.d = t.Design(pages, key, blk.get, feature)
        self.labels = self.d.labels

    def stat(self, labels):
        return self.d.stat(labels)

def distinct_perms(labels):
    return sorted(set(permutations(labels)))

def pooled(quires, perms, obs_labels=None):
    """Exact stratified test: every combination of within-quire relabelings; stat = mean of per-quire stats."""
    k = len(quires)
    ol = obs_labels or [q.labels for q in quires]
    obs = sum(q.stat(list(l)) for q, l in zip(quires, ol)) / k
    sums = [0.0]
    for q, pm in zip(quires, perms):
        row = [q.stat(list(x)) for x in pm]
        sums = [a + b for a in sums for b in row]
    null = [x / k for x in sums]
    return {"obs": obs, "relabelings": len(null), "p": sum(x >= obs - 1e-12 for x in null) / len(null), "null": null}

def per_quire(q, perms):
    obs = q.stat(q.labels)
    nul = [q.stat(list(pm)) for pm in perms]
    return {"obs": obs, "relabelings": len(perms), "p": sum(x >= obs - 1e-12 for x in nul) / len(nul)}

def describe(text, info):
    lay = layout(text, info)
    rep = {}
    for q, rows in lay.items():
        labs = [r[2] for r in rows]
        n = math.factorial(len(labs))
        for c in Counter(labs).values(): n //= math.factorial(c)
        rep[q] = {"bifolios": [{"leaves": list(r[0]), "pages": r[1], "hand": r[2], "hands_disagree": r[3],
                                "lang": sorted({str(info[p]["language"]) for p in r[1]}),
                                "sec": sorted({str(info[p]["section"]) for p in r[1]})} for r in rows],
                  "relabelings": n}
    return rep

def real_quires(text, info, feature=t.bigrams, skip=()):
    lay = layout(text, info)
    qs, names = [], []
    for q in MIXED:
        if q in skip: continue
        rows = lay[q]
        qs.append(Quire([{p: text[p] for p in r[1]} for r in rows], [r[2] for r in rows], feature)); names.append(q)
    return names, qs

def pool(text, info):
    """Hand-1 herbal bifolios with at least 3 text pages: list of {page: words}."""
    out = []
    for q, bs in bifolios(text, info, ["A", "B", "C", "D", "E", "F", "G", "O", "Q"]).items():
        for b, ps in sorted(bs.items()):
            ps = [p for p in ps if info[p]["hand"] == "1" and info[p]["section"] == "H"]
            if len(ps) >= 3: out.append({p: text[p] for p in ps})
    return out

def plant(bif, f, rnd):
    return {p: [["a" if g == "o" and rnd.random() < f else g for g in w] for w in ws] for p, ws in bif.items()}

def pseudo_labels(lay):
    out = {}
    for q, rows in lay.items():
        hs = [r[2] for r in rows]
        out[q] = ["x" if h == ("5" if q == "H" else "1") else "y" for h in hs]
    return out

def positive(text, info, lay, draws=20):
    bp, plab = pool(text, info), pseudo_labels(lay)
    pperms = [distinct_perms(plab[q]) for q in MIXED]
    rows = []
    nslots = sum(len(v) for v in plab.values())
    for f in (0.0, 0.01, 0.02, 0.05, 0.10, 0.20, 0.40):
        ps = []
        for k in range(draws):
            rnd = random.Random(465000 + k)
            pick = rnd.sample(range(len(bp)), nslots)
            rp = random.Random(46500 + k)
            qs, i = [], 0
            for q in MIXED:
                texts = []
                for lab in plab[q]:
                    b = bp[pick[i]]; i += 1
                    texts.append(plant(b, f, rp) if lab == "y" else b)
                qs.append(Quire(texts, plab[q]))
            ps.append(pooled(qs, pperms)["p"])
        rows.append({"f": f, "detected": sum(p < .01 for p in ps), "median_p": sorted(ps)[draws // 2], "p": ps})
        print(f"positive f={f:.2f} detected {rows[-1]['detected']}/{draws} median p {rows[-1]['median_p']:.5f}", flush=True)
    return {"pool_bifolios": len(bp), "slots": nslots, "rows": rows}

def negative(qs, perms, draws=20):
    rnd, ps = random.Random(2 if draws == 20 else 3), []
    for _ in range(draws):
        ol = []
        for q in qs:
            l = list(q.labels); rnd.shuffle(l); ol.append(l)
        ps.append(pooled(qs, perms, ol)["p"])
    return {"p": ps, "below_05": sum(p < .05 for p in ps)}

def svg(rows, path):
    W, H, L, B = 560, 300, 60, 40
    x = lambda i: L + i * (W - L - 20) / (len(rows) - 1)
    y = lambda v: H - B - v * (H - B - 20) / 20
    pts = " ".join(f"{x(i):.1f},{y(r['detected']):.1f}" for i, r in enumerate(rows))
    el = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif" font-size="12">',
          f'<rect width="{W}" height="{H}" fill="white"/>',
          f'<line x1="{L}" y1="{y(16)}" x2="{W-20}" y2="{y(16)}" stroke="#c0392b" stroke-dasharray="4"/>',
          f'<text x="{W-170}" y="{y(16)-4}" fill="#c0392b">pass bar: 16 of 20</text>',
          f'<polyline points="{pts}" fill="none" stroke="#1f6fb4" stroke-width="2"/>']
    for i, r in enumerate(rows):
        el.append(f'<circle cx="{x(i):.1f}" cy="{y(r["detected"]):.1f}" r="4" fill="#1f6fb4"/>')
        el.append(f'<text x="{x(i):.1f}" y="{H-B+18}" text-anchor="middle">{r["f"]*100:g}%</text>')
    for v in (0, 5, 10, 15, 20): el.append(f'<text x="{L-8}" y="{y(v)+4}" text-anchor="end">{v}</text>')
    el.append(f'<text x="{W/2}" y="{H-6}" text-anchor="middle">planted o to a share</text>')
    el.append(f'<text x="14" y="{H/2}" transform="rotate(-90 14 {H/2})" text-anchor="middle">draws with p &lt; .01 (of 20)</text></svg>')
    open(path, "w").write("\n".join(el))

def bif_dist(text, info, quire, leaves):
    pg = [p for p in info if info[p]["quire"] == quire and leaf(p) in leaves and p in text]
    return t.bigrams([w for p in pg for w in text[p]])

def run(text, info, out):
    lay = layout(text, info)
    perms_by = {q: distinct_perms([r[2] for r in lay[q]]) for q in MIXED}
    res = {"layout": describe(text, info)}
    perms = [perms_by[q] for q in MIXED]
    names, qs = real_quires(text, info)
    res["positive"] = positive(text, info, lay)
    svg(res["positive"]["rows"], out / "positive_control.svg")
    res["negative"] = negative(qs, perms)
    print("negative below .05:", res["negative"]["below_05"], "of 20", flush=True)
    res["negative_exploratory_200"] = negative(qs, perms, 200)
    print("exploratory negative below .05:", res["negative_exploratory_200"]["below_05"], "of 200", flush=True)
    pos_ok = next(r for r in res["positive"]["rows"] if r["f"] == .05)["detected"] >= 16
    res["controls_pass"] = bool(pos_ok and res["negative"]["below_05"] <= 2)
    print("controls pass:", res["controls_pass"], flush=True)
    json.dump(res, open(out / "t465.json", "w"))
    if not res["controls_pass"]: return
    res["scores"] = {}
    for fname, feat in (("bigram", t.bigrams), ("word", t.types)):
        for tag, skip in (("all six", ()), ("without H", ("H",))):
            ns, q2 = real_quires(text, info, feat, skip)
            pr = pooled(q2, [perms_by[q] for q in ns])
            s = sorted(pr["null"])
            row = {"obs": pr["obs"], "relabelings": pr["relabelings"], "p": pr["p"], "null_median": s[len(s) // 2],
                   "null_q99": s[int(len(s) * .99)],
                   "per_quire": {n: per_quire(q, perms_by[n]) for n, q in zip(ns, q2)}}
            res["scores"][f"{fname} | {tag}"] = row
            print(fname, tag, json.dumps({k: v for k, v in row.items() if k != "per_quire"}), flush=True)
            for n, v in row["per_quire"].items(): print("   ", n, json.dumps(v), flush=True)
    d = {}
    for q, hand, lv in (("D", 2, [26, 31]), ("E", 2, [33, 40]), ("E", 2, [34, 39]), ("F", 2, [43, 46]), ("G", 2, [50, 55])): d.setdefault("2", []).append(bif_dist(text, info, q, lv))
    d["5"] = [bif_dist(text, info, "F", [41, 48])]
    d["1"] = [bif_dist(text, info, q, lv) for q, lv in (("D", [25, 32]), ("E", [35, 38]), ("F", [42, 47]), ("G", [49, 56]))]
    import itertools, statistics
    m = lambda a, b: statistics.mean(t.jsd(x, y) for x in a for y in b)
    res["exploratory_F"] = {"hand2_vs_hand2": statistics.mean(t.jsd(x, y) for x, y in itertools.combinations(d["2"], 2)),
                            "hand5_vs_hand2": m(d["5"], d["2"]), "hand1_vs_hand2": m(d["1"], d["2"]),
                            "hand1_vs_hand1": statistics.mean(t.jsd(x, y) for x, y in itertools.combinations(d["1"], 2))}
    print("exploratory", json.dumps(res["exploratory_F"]))
    json.dump(res, open(out / "t465.json", "w"))

def main():
    import vx
    repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), Path(sys.argv[5])
    mode = sys.argv[6] if len(sys.argv) > 6 else "describe"
    vx.setup(repo, dl); out.mkdir(parents=True, exist_ok=True)
    info, text = t.page_info(repo / "voynich_20261028/data/ZL3b-n.txt"), t.load(repo)
    if mode == "describe":
        rep = describe(text, info)
        for q, r in rep.items():
            print(q, "relabelings", r["relabelings"])
            for b in r["bifolios"]: print("  ", b)
        print("pooled relabelings", math.prod(r["relabelings"] for r in rep.values()))
        json.dump(rep, open(out / "layout.json", "w"), indent=1)
    elif mode == "pool":
        print(len(pool(text, info)), [len(b) for b in pool(text, info)])
    else:
        run(text, info, out)

if __name__ == "__main__":
    main()
