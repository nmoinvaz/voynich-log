"""T1489 blind pass, Part 1: page style (overdispersion, residual, explained shares).
usage: t1489_style.py DL TIMM BLOCKS [PERMS_PER_BLOCK]"""
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1489_load as L

DL, TIMM = sys.argv[1], sys.argv[2]
BLOCKS = int(sys.argv[3]) if len(sys.argv) > 3 else 8
PER = int(sys.argv[4]) if len(sys.argv) > 4 else 50
MINW = 30
VOY = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.", re.S)
LAT = re.compile(r".", re.S)


def top(counter, k):
    return [x for x, _ in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:k]]


def build_features(words, unit):
    cu, c1, cl, c2, ce, cw = {}, {}, {}, {}, {}, {}
    for w in words:
        u = unit.findall(w)
        cw[w] = cw.get(w, 0) + 1
        for g in u:
            cu[g] = cu.get(g, 0) + 1
        c1[u[0]] = c1.get(u[0], 0) + 1
        cl[u[-1]] = cl.get(u[-1], 0) + 1
        if len(u) >= 2:
            k = "".join(u[:2]); c2[k] = c2.get(k, 0) + 1
            k = "".join(u[-2:]); ce[k] = ce.get(k, 0) + 1
    feats = []
    for g in top(cu, 12): feats.append(("glyph " + g, "u", g))
    for g in top(c1, 8): feats.append(("starts with " + g, "s", g))
    for g in top(cl, 8): feats.append(("ends with " + g, "e", g))
    for g in top(c2, 8): feats.append(("start %s-" % g, "s2", g))
    for g in top(ce, 8): feats.append(("ending -%s" % g, "e2", g))
    for g in top(cw, 10): feats.append(("word " + g, "w", g))
    feats.append(("word length", "len", None))
    return feats


def type_features(w, feats, unit):
    u = unit.findall(w)
    out = []
    for i, (name, kind, arg) in enumerate(feats):
        if kind == "u": v = int(arg in u) if os.environ.get("GLYPHBIN") else u.count(arg)
        elif kind == "s": v = int(u[0] == arg)
        elif kind == "e": v = int(u[-1] == arg)
        elif kind == "s2": v = int(len(u) >= 2 and "".join(u[:2]) == arg)
        elif kind == "e2": v = int(len(u) >= 2 and "".join(u[-2:]) == arg)
        elif kind == "w": v = int(w == arg)
        else: v = len(u)
        if v: out.append((i, v))
    return out


class Text:
    def __init__(self, pages, unit):
        self.unit = unit
        words = [w for p in pages for w in p]
        self.feats = build_features(words, unit)
        self.vocab = {}
        self.ids = [[self.vocab.setdefault(w, len(self.vocab)) for w in p] for p in pages]
        self.tf = [None] * len(self.vocab)
        for w, i in self.vocab.items():
            self.tf[i] = type_features(w, self.feats, unit)
        self.sizes = [len(p) for p in self.ids]
        self.nf = len(self.feats)
        self.N = sum(self.sizes)

    def page_sums(self, id_pages):
        out = []
        for p in id_pages:
            s = [0] * self.nf
            cnt = {}
            for t in p:
                cnt[t] = cnt.get(t, 0) + 1
            for t, c in cnt.items():
                for i, v in self.tf[t]:
                    s[i] += v * c
            out.append(s)
        return out

    def V(self, sums, groups):
        """weighted variance of page means around their group mean, divided by words"""
        res = [0.0] * self.nf
        for g in groups:
            ng = sum(self.sizes[k] for k in g)
            for f in range(self.nf):
                tot = sum(sums[k][f] for k in g)
                q = sum(sums[k][f] * sums[k][f] / self.sizes[k] for k in g)
                res[f] += q - tot * tot / ng
        return [r / self.N for r in res]

    def permuted_V(self, groups, rng):
        """groups: lists of page indices; words permuted within each group."""
        pp = [None] * len(self.ids)
        for g in groups:
            flat = [t for k in g for t in self.ids[k]]
            rng.shuffle(flat)
            i = 0
            for k in g:
                pp[k] = flat[i:i + self.sizes[k]]
                i += self.sizes[k]
        return self.V(self.page_sums(pp), groups)

    def od(self, groups, label):
        vobs = self.V(self.page_sums(self.ids), groups)
        rng = random.Random("1489:od:" + label)
        blocks = []
        for b in range(BLOCKS):
            acc = [0.0] * self.nf
            for _ in range(PER):
                v = self.permuted_V(groups, rng)
                for f in range(self.nf): acc[f] += v[f]
            blocks.append([a / PER for a in acc])
        return vobs, blocks


def median(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def summarize(txt, groups, label):
    vobs, blocks = txt.od(groups, label)
    meanp = [sum(b[f] for b in blocks) / BLOCKS for f in range(txt.nf)]
    od = [vobs[f] / meanp[f] if meanp[f] else float("nan") for f in range(txt.nf)]
    meds = [median([vobs[f] / b[f] for f in range(txt.nf)]) for b in blocks]
    m = sum(meds) / BLOCKS
    sd = math.sqrt(sum((x - m) ** 2 for x in meds) / (BLOCKS - 1))
    return od, median(od), sd


def explained(txt, labels):
    sums = txt.page_sums(txt.ids)
    N = txt.N
    out = []
    for f in range(txt.nf):
        means = [s[f] / n for s, n in zip(sums, txt.sizes)]
        M = sum(s[f] for s in sums) / N
        sst = sum(n * (m - M) ** 2 for m, n in zip(means, txt.sizes))
        row = {}
        for name, lab in labels.items():
            gs, gn = {}, {}
            for m, n, l in zip(means, txt.sizes, lab):
                gs[l] = gs.get(l, 0.0) + m * n; gn[l] = gn.get(l, 0) + n
            ssw = sum(n * (m - gs[l] / gn[l]) ** 2 for m, n, l in zip(means, txt.sizes, lab))
            row[name] = 1 - ssw / sst if sst else float("nan")
        out.append(row)
    return out


def cut(words, sizes):
    pages, i = [], 0
    for n in sizes:
        if i + n > len(words): break
        pages.append(words[i:i + n]); i += n
    return pages


zl = L.zl_pages(os.path.join(DL, "ivtff", "ZL3b-n.txt"))
pl = L.pliny_words(os.path.join(DL, "pliny", "phi0978.phi001.perseus-lat2.xml"))
tm = L.timm_words(TIMM)
pages = [p for p in zl if p["attrs"].get("$L") in ("A", "B") and len(p["words"]) >= MINW]
print("pages", len(pages), "A", sum(p["attrs"]["$L"] == "A" for p in pages), "B", sum(p["attrs"]["$L"] == "B" for p in pages))
print("blocks", BLOCKS, "perms per block", PER)

# pooled Voynich table
txt = Text([p["words"] for p in pages], VOY)
lang = [p["attrs"]["$L"] for p in pages]
hand = [p["attrs"].get("$H", "?") for p in pages]
sect = [p["attrs"].get("$I", "?") for p in pages]
quire = [p["attrs"].get("$Q", "?") for p in pages]


def groups_of(keys):
    g = {}
    for k, key in enumerate(keys): g.setdefault(key, []).append(k)
    return [g[k] for k in sorted(g)]


od, med, sd = summarize(txt, groups_of(lang), "pool")
res, medr, sdr = summarize(txt, groups_of(list(zip(lang, hand, sect))), "resid")
ex = explained(txt, {"language": lang, "hand": hand, "section": sect, "quire": quire})
print("pooled median overdispersion %.2f (sd of block medians %.3f), residual median %.2f (sd %.3f)" % (med, sd, medr, sdr))
order = sorted(range(txt.nf), key=lambda f: -od[f])
print("feature\tOD\tresidual\tlanguage\thand\tsection\tquire")
for f in order[:25]:
    e = ex[f]
    print("%s\t%.1f\t%.1f\t%.0f%%\t%.0f%%\t%.0f%%\t%.0f%%" % (txt.feats[f][0], od[f], res[f], 100 * e["language"], 100 * e["hand"], 100 * e["section"], 100 * e["quire"]))
print("features", txt.nf, "levels: lang", len(set(lang)), "hand", len(set(hand)), "section", len(set(sect)), "quire", len(set(quire)))

# per text
for lg in "AB":
    sub = [p["words"] for p in pages if p["attrs"]["$L"] == lg]
    sizes = [len(p) for p in sub]
    for label, pg, unit in (("Voynich " + lg, sub, VOY), ("Pliny %s sizes" % lg, cut(pl, sizes), LAT), ("Timm %s sizes" % lg, cut(tm, sizes), VOY)):
        t = Text(pg, unit)
        odl, m, s = summarize(t, [list(range(len(pg)))], label)
        f = max(range(t.nf), key=lambda i: odl[i])
        print("%s\tpages=%d\tmedian=%.2f\tsd_blocks=%.3f\tmost variable: %s (%.1f)" % (label, len(pg), m, s, t.feats[f][0], odl[f]))
