"""T459: does scribal hand drive vocabulary? Also page_info(). Usage: t459_hands.py REPO BIBLES WORK DL OUT"""
import json, math, random, re, sys
from collections import Counter
from itertools import combinations
from pathlib import Path

ZL = Path("/Users/nathan/Source/voynich-research/voynich_20261028/data/ZL3b-n.txt")

def page_info(path=ZL):
    """{page: {hand, section, quire, language}} from ZL3b headers; hand is Davis's ($H), None if unset."""
    out = {}
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if m:
            v = dict(re.findall(r"\$(\w)=([^\s>]+)", m[2]))
            out[m[1]] = {"hand": v.get("H"), "section": v.get("I"), "quire": v.get("Q"), "language": v.get("L")}
    return out

def bigrams(words):
    return Counter(p for w in words for p in zip(["^"] + w, w + ["$"]))

def types(words):
    return Counter("".join(w) for w in words)

def jsd(a, b):
    na, nb, d = sum(a.values()), sum(b.values()), 0.0
    for k in sorted(a.keys() | b.keys(), key=repr):
        p, q = a[k] / na, b[k] / nb; m = (p + q) / 2
        d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
    return d / 2

class Design:
    """Pages grouped into blocks; labels move by block."""
    def __init__(self, pages, key, block, feature=bigrams):
        self.blocks = sorted({block(p) for p in pages})
        self.labels = []
        members = []
        for b in self.blocks:
            members.append([p for p in pages if block(p) == b]); self.labels.append(key[members[-1][0]])
        self.sizes = [len(m) for m in members]
        vec = [[feature(pages[p]) for p in m] for m in members]
        n = len(vec)
        self.sum = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i, n):
                if i == j: s = 2 * sum(jsd(a, b) for a, b in combinations(vec[i], 2))
                else: s = sum(jsd(a, b) for a in vec[i] for b in vec[j])
                self.sum[i][j] = self.sum[j][i] = s

    def stat(self, labels):
        hands = {}
        for i, h in enumerate(labels): hands.setdefault(h, []).append(i)
        size = {h: sum(self.sizes[i] for i in g) for h, g in hands.items()}
        within = {h: sum(self.sum[i][j] for i in g for j in g) / (size[h] * (size[h] - 1)) for h, g in hands.items()}
        d = [sum(self.sum[i][j] for i in hands[a] for j in hands[b]) / (size[a] * size[b]) - (within[a] + within[b]) / 2
             for a, b in combinations(sorted(hands), 2)]
        return sum(d) / len(d)

    def relabelings(self):
        n = math.factorial(len(self.labels))
        for c in Counter(self.labels).values(): n //= math.factorial(c)
        return n

    def null(self, draws=10000, seed=459):
        rnd, lab, out = random.Random(seed), list(self.labels), []
        for _ in range(draws):
            rnd.shuffle(lab); out.append(self.stat(lab))
        return out

def pval(obs, null):
    return (1 + sum(x >= obs - 1e-12 for x in null)) / (len(null) + 1)

def load(repo):
    """{page: paragraph words as glyph lists}."""
    from t130_133 import zl_lines
    out = {}
    for _, pg, words, _, _ in zl_lines(repo): out.setdefault(pg, []).extend(words)
    return out

def section(text, info, sec, lang=None):
    ps = [p for p in text if info[p]["section"] == sec and (lang is None or info[p]["language"] == lang)]
    n = Counter(info[p]["hand"] for p in ps)
    hands = {h for h, c in n.items() if c >= 3 and h not in (None, "@")}
    return {p: text[p] for p in ps if info[p]["hand"] in hands}, n

def design(pages, info, feature=bigrams):
    hand = {p: info[p]["hand"] for p in pages}
    return Design(pages, hand, lambda p: (info[p]["quire"], info[p]["hand"]), feature)

def positive(pages, info):
    """Planted o->a in pseudo-hands made of 4 quires of hand 1; exact p over all such splits."""
    base = {p: w for p, w in pages.items() if info[p]["hand"] == "1"}
    quire = {p: info[p]["quire"] for p in base}
    quires = sorted(set(quire.values()))
    splits = list(combinations(quires, 4))
    rnd = random.Random(1)
    draws = rnd.sample(splits, 20)
    rows = []
    for f in (0.0, 0.01, 0.02, 0.05, 0.10, 0.20, 0.40):
        ps = []
        for k, split in enumerate(draws):
            r = random.Random(100 + k)
            planted = {p: [["a" if g == "o" and quire[p] in split and r.random() < f else g for g in w] for w in ws]
                       for p, ws in base.items()}
            d = Design(planted, {p: "x" if quire[p] in split else "y" for p in base}, quire.get)
            obs = d.stat(d.labels)
            null = [d.stat(["x" if q in s else "y" for q in d.blocks]) for s in splits]
            ps.append(sum(x >= obs - 1e-12 for x in null) / len(null))
        rows.append({"f": f, "detected": sum(p < .01 for p in ps), "median_p": sorted(ps)[10], "p": ps})
    return {"pages": len(base), "quires": len(quires), "splits": len(splits), "rows": rows}

def main():
    import vx
    repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), Path(sys.argv[5])
    vx.setup(repo, dl)
    out.mkdir(parents=True, exist_ok=True)
    info, text = page_info(repo / "voynich_20261028/data/ZL3b-n.txt"), load(repo)
    res = {"sections": {}}
    for sec in sorted({info[p]["section"] for p in text}):
        pages, n = section(text, info, sec)
        hands = {info[p]["hand"] for p in pages}
        row = {"pages_by_hand": dict(n), "eligible": sorted(hands)}
        if len(hands) >= 2:
            d = design(pages, info)
            row["blocks"] = [[*b, s] for b, s in zip(d.blocks, d.sizes)]
            row["relabelings"] = d.relabelings()
        res["sections"][sec] = row
        print(sec, json.dumps(row), flush=True)

    herbal, _ = section(text, info, "H")
    res["positive"] = positive(herbal, info)
    for r in res["positive"]["rows"]:
        print(f"positive f={r['f']:.2f} detected {r['detected']}/20 median p {r['median_p']:.4f}", flush=True)
    d = design(herbal, info)
    null, rnd, ps = d.null(), random.Random(2), []
    for _ in range(20):
        lab = list(d.labels); rnd.shuffle(lab); ps.append(pval(d.stat(lab), null))
    res["negative"] = {"p": ps, "below_05": sum(p < .05 for p in ps)}
    print("negative below .05:", res["negative"]["below_05"], "of 20", flush=True)
    pos_ok = next(r for r in res["positive"]["rows"] if r["f"] == .05)["detected"] >= 16
    res["controls_pass"] = pos_ok and res["negative"]["below_05"] <= 2
    print("controls pass:", res["controls_pass"])

    if res["controls_pass"]:
        res["tests"] = {}
        b_pages, _ = section(text, info, "H", "B")
        for name, pages in (("H", herbal), ("H, language B", b_pages)):
            for fname, feat in (("bigram", bigrams), ("word", types)):
                d = design(pages, info, feat)
                null, obs = d.null(), d.stat(d.labels)
                res["tests"][f"{name} | {fname}"] = {"pages": len(pages), "blocks": len(d.blocks), "relabelings": d.relabelings(),
                                                     "observed": obs, "p": pval(obs, null), "null": null}
                s = sorted(null)
                print(f"{name} {fname}: observed {obs:.5f} null median {s[5000]:.5f} q99 {s[9900]:.5f} p {pval(obs, null):.4f}")
    json.dump(res, open(out / "t459.json", "w"))

if __name__ == "__main__":
    main()
