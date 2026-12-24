"""T1578: my own versions of the 42 Table 1 measures (standard library only).
usage: python3 -I -B t1578_feat.py DL OUT [NEXC]
Computes, for the 5 published Voynich and 38 published gibberish texts, the mean of each measure over NEXC random
contiguous 200-word excerpts and compares with metrics_paperv1.csv.
"""
import sys, os, csv, json, random, math, zlib, zipfile, re
from collections import Counter
from functools import lru_cache

DL, OUT = sys.argv[1], sys.argv[2]
NEXC = int(sys.argv[3]) if len(sys.argv) > 3 else 40
os.makedirs(OUT, exist_ok=True)


@lru_cache(maxsize=None)
def lev(a, b):
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def mean(v):
    return sum(v) / len(v) if v else 0.0


def sd(v):
    if len(v) < 2:
        return 0.0
    m = mean(v)
    return (sum((x - m) ** 2 for x in v) / len(v)) ** 0.5


def skew(v):
    if len(v) < 2:
        return 0.0
    m = mean(v)
    s = sd(v)
    if s == 0:
        return 0.0
    return sum(((x - m) / s) ** 3 for x in v) / len(v)


def dist3(v, p):
    return {p + "_mean": mean(v), p + "_std": sd(v), p + "_skew": skew(v)}


def moran(v):
    n = len(v)
    if n < 3:
        return 0.0
    m = mean(v)
    den = sum((x - m) ** 2 for x in v)
    if den == 0:
        return 0.0
    num = sum((v[i] - m) * (v[i + 1] - m) for i in range(n - 1))
    # symmetric adjacent weights: W = 2(n-1), numerator counts each pair twice
    return (n / (2 * (n - 1))) * (2 * num) / den


def bias(items_by_pos, nbins):
    """items_by_pos: list of (item, relative position in [0,1)); returns weighted CV distribution"""
    heat = {}
    for it, rp in items_by_pos:
        b = min(nbins - 1, int(rp * nbins))
        heat.setdefault(it, [0] * nbins)[b] += 1
    cvs = []
    for it in sorted(heat):
        h = heat[it]
        m = mean(h)
        c = sd(h) / m if m else 0.0
        cvs.extend([c] * sum(h))
    return cvs


def expfit(vals):
    """slope of log frequency on rank -> beta = -1/slope; sorted descending"""
    ys = [math.log(v) for v in sorted(vals, reverse=True) if v > 0]
    n = len(ys)
    if n < 3:
        return 0.0
    xs = list(range(n))
    mx, my = mean(xs), mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sl = sxy / sxx
    return -1.0 / sl if sl < 0 else 0.0


def measures(lines):
    """lines: list of list of words (200-word excerpt)"""
    words = [w for l in lines for w in l]
    n = len(words)
    f = {}
    lens = [len(w) for w in words]
    f.update(dist3(lens, "wordlen"))
    voc = sorted(set(words))
    f.update(dist3([len(w) for w in voc], "wordlen_unique"))
    f["wordlen_autocorr"] = moran(lens)
    # vocabulary diversity
    wu = []
    for w in voc:
        d = [lev(w, o) for o in voc if o != w]
        wu.append(mean(d) / len(w) if d else 0.0)
    f.update(dist3(wu, "wordunique"))
    wum = mean(wu) or 1.0
    wc = []
    for a, b in zip(words, words[1:]):
        wc.append(lev(a, b) / len(b) / wum)
    f.update(dist3(wc, "wordchange"))
    # word frequency
    wf = Counter(words)
    f["worddist_max"] = max(wf.values())
    f["worddist_shape"] = expfit(list(wf.values()))
    # word bias over sample, and in lines
    pos = [(w, i / n) for i, w in enumerate(words)]
    f.update(dist3(bias(pos, 5), "wordbias"))
    pl = []
    for l in lines:
        for i, w in enumerate(l):
            pl.append((w, i / len(l)))
    f.update(dist3(bias(pl, 5), "wordbias_lines"))
    # characters
    text = "\n".join(" ".join(l) for l in lines)
    chars = [c for c in text if c not in " \n"]
    cf = Counter(chars)
    tot = sum(cf.values())
    f["chardist_max"] = max(cf.values()) / tot
    f["chardist_shape"] = expfit([v / tot for v in cf.values()])
    cp = []
    for l in lines:
        s = " ".join(l)
        L = len(s)
        for i, c in enumerate(s):
            if c != " ":
                cp.append((c, i / L))
    f.update(dist3(bias(cp, 10), "charbias"))
    cw = []
    for w in words:
        for i, c in enumerate(w):
            cw.append((c, i / len(w)))
    f.update(dist3(bias(cw, 5), "charbias_words"))
    # n-grams of characters inside words (1-3)
    ng = Counter()
    for w in words:
        for k in (1, 2, 3):
            for i in range(len(w) - k + 1):
                ng[w[i:i + k]] += 1
    f["ngramdist_max"] = max(ng.values())
    f["ngramdist_shape"] = expfit(list(ng.values()))
    f["unique_ngrams"] = len(ng)
    f["unique_chars"] = len(cf)
    f["unique_words"] = len(voc)
    f["compression"] = 100.0 * len(zlib.compress(text.encode("utf-8"), 9)) / len(text.encode("utf-8"))
    # second-order conditional entropy over the character stream with spaces
    s = text.replace("\n", " ")
    tri, bi = Counter(), Counter()
    for i in range(len(s) - 2):
        tri[s[i:i + 3]] += 1
        bi[s[i:i + 2]] += 1
    N = sum(tri.values())
    h = 0.0
    for t, v in sorted(tri.items()):
        h -= v / N * math.log2(v / bi[t[:2]])
    f["entropy"] = h
    # pairs
    bg = Counter(zip(words, words[1:]))
    flipped = sum(v for (a, b), v in bg.items() if (b, a) in bg and a != b)
    f["flipped_pairs"] = flipped / max(1, sum(bg.values()))
    cs = "".join(chars)
    f["repeated_chars"] = sum(1 for a, b in zip(cs, cs[1:]) if a == b) / max(1, len(cs) - 1)
    f["tripled_chars"] = sum(1 for a, b, c in zip(cs, cs[1:], cs[2:]) if a == b == c) / max(1, len(cs) - 2)
    f["repeated_words"] = sum(1 for a, b in zip(words, words[1:]) if a == b) / max(1, n - 1)
    f["tripled_words"] = sum(1 for a, b, c in zip(words, words[1:], words[2:]) if a == b == c) / max(1, n - 2)
    return f


def excerpt(lines, rng, N=200):
    allw = sum(len(l) for l in lines)
    if allw <= N:
        return lines
    st = rng.randrange(0, allw - N + 1)
    out, pos, k = [], 0, 0
    for l in lines:
        if pos + len(l) <= st:
            pos += len(l)
            continue
        a = max(0, st - pos)
        seg = l[a:][: N - k]
        pos += len(l)
        if seg:
            out.append(seg)
            k += len(seg)
        if k >= N:
            break
    return out


def text_lines(raw):
    return [l.split() for l in raw.splitlines() if l.split()]


def mean_measures(lines, seed, nexc):
    rng = random.Random(seed)
    rows = [measures(excerpt(lines, rng)) for _ in range(nexc)]
    keys = sorted(rows[0])
    return {k: (mean([r[k] for r in rows]), sd([r[k] for r in rows]) / math.sqrt(len(rows))) for k in keys}


def load_published():
    rows = list(csv.reader(open(os.path.join(DL, "gaskell", "repo", "results", "metrics_paperv1.csv"), encoding="utf-8")))
    return rows[0][1:], {r[0]: [v for v in r[1:]] for r in rows[1:]}


def main():
    head, pub = load_published()
    texts = {}
    z = zipfile.ZipFile(os.path.join(DL, "gaskell", "repo", "data", "voynichese.zip"))
    for nm in sorted(z.namelist()):
        key = nm[:-4]
        texts[key] = text_lines(z.read(nm).decode("utf-8", "replace"))
    zg = zipfile.ZipFile(os.path.join(DL, "gaskell", "repo", "data", "gibberish_transcriptions.zip"))
    for nm in sorted(zg.namelist()):
        texts[nm[:-4]] = text_lines(zg.read(nm).decode("utf-8", "replace"))
    out = {"nexc": NEXC, "texts": {}}
    for i, key in enumerate(sorted(texts)):
        if key not in pub:
            out["texts"][key] = {"missing_in_published": True}
            continue
        mm = mean_measures(texts[key], 1578 + i, NEXC)
        out["texts"][key] = {k: {"mine": round(v[0], 6), "se": round(v[1], 6),
                                 "pub": float(pub[key][head.index(k)]) if k in head else None,
                                 "pub_digits": pub[key][head.index(k)] if k in head else None}
                             for k, v in mm.items()}
    json.dump(out, open(os.path.join(OUT, "stage1_features.json"), "w"), sort_keys=True, indent=1)


main()
