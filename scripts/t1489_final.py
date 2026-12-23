"""T1489 final pass (after reading the reviewed code's conventions).
usage: t1489_final.py DL TIMM OUTDIR BRACE   (BRACE = keep | drop)"""
import json
import math
import os
import random
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1489_conv as C

DL, TIMM, OUT, BRACE = sys.argv[1:5]
KW_DRAWS = 400
POOL_BLOCKS, POOL_PER = 8, 50
MED_BLOCKS, MED_PER = 20, 20


def top(counter, k):
    return [x for x, _ in sorted(counter.items(), key=lambda kv: -kv[1])[:k]]


def build_features(words):
    g = Counter(x for w in words for x in w)
    f1 = Counter(w[0] for w in words)
    fl = Counter(w[-1] for w in words)
    st = Counter(w[:2] for w in words if len(w) >= 2)
    en = Counter(w[-2:] for w in words if len(w) >= 2)
    tw = Counter(words)
    s = "".join
    feats = []
    feats += [("glyph " + x, "u", x) for x in top(g, 14)]
    feats += [("starts with " + x, "s", x) for x in top(f1, 8)]
    feats += [("ends with " + x, "e", x) for x in top(fl, 6)]
    feats += [("start %s-" % s(x), "s2", x) for x in top(st, 8)]
    feats += [("ending -%s" % s(x), "e2", x) for x in top(en, 8)]
    feats += [("word " + s(x), "w", x) for x in top(tw, 10)]
    feats.append(("word length", "len", None))
    return feats


def value(w, kind, arg):
    if kind == "u": return sum(c == arg for c in w) / len(w)
    if kind == "s": return float(w[0] == arg)
    if kind == "e": return float(w[-1] == arg)
    if kind == "s2": return float(w[:2] == arg)
    if kind == "e2": return float(w[-2:] == arg)
    if kind == "w": return float(w == arg)
    return float(len(w))


class Text:
    def __init__(self, pages):
        words = [w for p in pages for w in p]
        self.feats = build_features(words)
        vocab = {}
        self.ids = [[vocab.setdefault(w, len(vocab)) for w in p] for p in pages]
        self.tf = [None] * len(vocab)
        for w, i in vocab.items():
            self.tf[i] = [(k, v) for k, (_, kind, arg) in enumerate(self.feats) if (v := value(w, kind, arg))]
        self.sizes = [len(p) for p in self.ids]
        self.nf = len(self.feats)
        self.N = sum(self.sizes)

    def sums(self, id_pages):
        out = []
        for p in id_pages:
            s = [0.0] * self.nf
            for t, c in Counter(p).items():
                for k, v in self.tf[t]:
                    s[k] += v * c
            out.append(s)
        return out

    def disp(self, sums, groups):
        res = [0.0] * self.nf
        for g in groups:
            for f in range(self.nf):
                tot = sum(sums[k][f] for k in g)
                n = sum(self.sizes[k] for k in g)
                mean = tot / n
                res[f] += sum(self.sizes[k] * (sums[k][f] / self.sizes[k] - mean) ** 2 for k in g)
        return res

    def permuted(self, groups, rng):
        pp = [None] * len(self.ids)
        for g in groups:
            flat = [t for k in g for t in self.ids[k]]
            rng.shuffle(flat)
            i = 0
            for k in g:
                pp[k] = flat[i:i + self.sizes[k]]
                i += self.sizes[k]
        return pp

    def od_blocks(self, groups, label, blocks, per):
        obs = self.disp(self.sums(self.ids), groups)
        rng = random.Random("1489:od:" + label)
        out = []
        for _ in range(blocks):
            acc = [0.0] * self.nf
            for _ in range(per):
                d = self.disp(self.sums(self.permuted(groups, rng)), groups)
                acc = [a + x for a, x in zip(acc, d)]
            out.append([a / per for a in acc])
        return obs, out

    def explained(self, labels):
        sm = self.sums(self.ids)
        N = self.N
        rows = []
        for f in range(self.nf):
            m = [s[f] / n for s, n in zip(sm, self.sizes)]
            M = sum(s[f] for s in sm) / N
            tot = sum(n * (v - M) ** 2 for n, v in zip(self.sizes, m))
            row = {}
            for name, lab in labels.items():
                gm = {}
                for l, n, v in zip(lab, self.sizes, m):
                    a = gm.setdefault(l, [0.0, 0]); a[0] += n * v; a[1] += n
                row[name] = sum(a[1] * (a[0] / a[1] - M) ** 2 for a in gm.values()) / tot if tot else 0.0
            rows.append(row)
        return rows


def median(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def groups_of(keys):
    g = {}
    for k, key in enumerate(keys): g.setdefault(key, []).append(k)
    return [g[k] for k in sorted(g)]


def keywords(pages):
    c = Counter(w for p in pages for w in p)
    best = Counter()
    for p in pages:
        for w, k in Counter(p).items(): best[w] = max(best[w], k)
    return sum(1 for w, n in c.items() if n >= 4 and best[w] / n >= .5)


def kw_draws(pages, label):
    obs = keywords(pages)
    flat = [w for p in pages for w in p]
    sizes = [len(p) for p in pages]
    rng = random.Random("1489:kw:" + label)
    vals = []
    for _ in range(KW_DRAWS):
        rng.shuffle(flat)
        vals.append(keywords(C.cut(flat, sizes)))
    mean = sum(vals) / KW_DRAWS
    sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / (KW_DRAWS - 1))
    return {"pages": len(pages), "words": len(flat), "kw": obs, "mean": mean, "sd": sd, "draws": KW_DRAWS}


zl = C.zl(os.path.join(DL, "ivtff", "ZL3b-n.txt"), BRACE)
pl = C.pliny(os.path.join(DL, "pliny", "phi0978.phi001.perseus-lat2.xml"))
tm = C.timm(TIMM)
P = [p for L in "AB" for p in zl if p[1] == L and len(p[3]) >= 30]
res = {"brace": BRACE, "pages": len(P), "A": sum(p[1] == "A" for p in P), "B": sum(p[1] == "B" for p in P),
       "pliny_words": len(pl), "timm_words": len(tm), "kw": {}, "texts": {}}

for L in "AB":
    vp = [p[3] for p in P if p[1] == L]
    sizes = [len(p) for p in vp]
    cases = [("Voynich " + L, vp), ("Pliny %s sizes" % L, C.cut(pl, sizes)), ("Timm %s sizes" % L, C.cut(tm, sizes))]
    for name, pg in cases:
        res["kw"][name] = kw_draws([p for p in pg if p], name)
        t = Text([p for p in pg if len(p) >= 30])
        obs, blocks = t.od_blocks([list(range(len(t.ids)))], name, MED_BLOCKS, MED_PER)
        ods = [[o / b[f] for f, o in enumerate(obs)] for b in blocks]
        meds = [median(x) for x in ods]
        mean_od = [obs[f] / (sum(b[f] for b in blocks) / len(blocks)) for f in range(t.nf)]
        f = max(range(t.nf), key=lambda i: mean_od[i])
        m = sum(meds) / len(meds)
        res["texts"][name] = {"pages": len(t.ids), "median": median(mean_od), "mean_block_median": m,
                              "sd_block": math.sqrt(sum((x - m) ** 2 for x in meds) / (len(meds) - 1)),
                              "top": t.feats[f][0], "top_od": mean_od[f]}

pt = Text([p[3] for p in P])
lang = [p[1] for p in P]; hand = [p[2].get("H", "?") for p in P]; sect = [p[2].get("I", "?") for p in P]; quire = [p[2].get("Q", "?") for p in P]
res["levels"] = {"lang": len(set(lang)), "hand": len(set(hand)), "section": len(set(sect)), "quire": len(set(quire))}
obs0, b0 = pt.od_blocks(groups_of(lang), "pool", POOL_BLOCKS, POOL_PER)
obs1, b1 = pt.od_blocks(groups_of(list(zip(lang, hand, sect))), "resid", POOL_BLOCKS, POOL_PER)
ex = pt.explained({"lang": lang, "hand": hand, "section": sect, "quire": quire})
rows = []
for f in range(pt.nf):
    rows.append({"name": pt.feats[f][0],
                 "od": obs0[f] / (sum(b[f] for b in b0) / POOL_BLOCKS), "od_blocks": [obs0[f] / b[f] for b in b0],
                 "res": obs1[f] / (sum(b[f] for b in b1) / POOL_BLOCKS), "res_blocks": [obs1[f] / b[f] for b in b1], **ex[f]})
res["pool"] = {"rows": rows, "median_od": median([r["od"] for r in rows]), "median_res": median([r["res"] for r in rows]),
               "median_od_blocks": [median([obs0[f] / b[f] for f in range(pt.nf)]) for b in b0],
               "median_res_blocks": [median([obs1[f] / b[f] for f in range(pt.nf)]) for b in b1]}
json.dump(res, open(os.path.join(OUT, "final_%s.json" % BRACE), "w"), indent=1, sort_keys=True)
print("done", BRACE)
