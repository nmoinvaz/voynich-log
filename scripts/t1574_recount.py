"""T112 and T114 recount under the reviewed code's conventions. Imports none of the reviewed
scripts. Usage: t1574_recount.py DL REPO OUT"""
import collections, csv, html, json, math, operator, random, re, statistics, sys, unicodedata
from pathlib import Path

DL, REPO, OUT = map(Path, sys.argv[1:4])
UNITS, PAGE, SEEDS, CAP = 600000, 300, 20, 20000
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
KEYS = ["pair order", "place info", "two-way pairs", "next-symbol bits", "symbols per unit",
        "top-5 share", "next word repeats", "next word one-off"]
PCT = {"pair order", "place info", "two-way pairs", "top-5 share"}
csv.field_size_limit(10**9)


def voynich(keep_braces=False):
    lang, out = {}, {"A": [], "B": []}
    for raw in open(REPO / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?(P\w?)>\s*(.*)", raw)
        if not m or lang.get(m[1]) not in out:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", t).replace(",", ".")
        out[lang[m[1]]] += [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
    return out


def ratios(seq, partial=False, lags=range(1, 11)):
    obs, exp = collections.Counter(), collections.Counter()
    for s in range(0, len(seq) if partial else len(seq) - PAGE + 1, PAGE):
        p = seq[s:s + PAGE]
        n = len(p)
        if n < 2:
            continue
        share = sum(c * (c - 1) for c in collections.Counter(p).values()) / (n * (n - 1))
        for d in lags:
            if n > d:
                obs[d] += sum(map(operator.eq, p, p[d:]))
                exp[d] += share * (n - d)
    return [obs[d] / exp[d] for d in lags]


def three(r):
    return [r[0], r[1], sum(r[2:]) / 8]


def chant_rows():
    def folio(f):
        m = re.match(r"(\d+)([rv]?)", f or "")
        return (int(m[1]), m[2]) if m else (10**9, "")

    def seq(x):
        try:
            return float(x)
        except ValueError:
            return 1e9
    rows = [r for r in csv.DictReader(open(DL / "cantus/csv/chant.csv", encoding="utf-8")) if r["volpiano"]]
    file_order = [r["volpiano"] for r in rows]
    rows.sort(key=lambda r: (r["source_id"], folio(r["folio"]), seq(r["sequence"])))
    return [r["volpiano"] for r in rows], file_order, rows


def words_of(v, bars=True):
    """Words as lists of neumes. Barlines, line and page breaks and gaps end a word."""
    v = re.sub(r"^1", "", v).replace("|", "")
    v = re.sub(r"77|7|[3456]", " | " if bars else "", v)
    v = re.sub(r"[iIwxyzWXYZ0128]", "", v)
    out, word, neu = [], [], ""
    for tok in re.findall(r"\||[9a-sA-S]+|-+", v) + ["|"]:
        if tok == "|" or tok[0] == "-":
            if neu:
                word.append(neu.lower())
                neu = ""
            if (tok == "|" or len(tok) >= 3) and word:
                out.append(word)
                word = []
        else:
            neu += tok
    return out


class Chant:
    def __init__(self, chants, level, carry=False, bars=True):
        self.units, self.mixed, prev = [], [], None
        for v in chants:
            if not carry:
                prev = None
            for word in words_of(v, bars):
                for u in (word if level == "neume" else ["".join(word)]):
                    flags = []
                    for c in u:
                        flags.append(c == prev)
                        prev = c
                    if any(flags):
                        self.mixed.append((len(self.units), flags))
                    self.units.append(u)
            if len(self.units) >= UNITS * 1.5:
                break

    def draws(self, seed):
        rng = random.Random(seed)
        return [(i, [rng.random() if f else 2.0 for f in fl]) for i, fl in self.mixed]

    def merged(self, draws, q):
        out = self.units[:]
        for i, r in draws:
            out[i] = "".join([c for c, x in zip(self.units[i], r) if not x < q])
        out = [u for u in out if u]
        assert len(out) >= UNITS
        return out[:UNITS]


def search(chant, draws, partial=False):
    """Grid of 0.1 steps, then six halvings inside the first bracket of lag 1 = 1.25."""
    at = lambda q: three(ratios(chant.merged(draws, q), partial))
    grid = {i / 10: at(i / 10) for i in range(11)}
    qs = sorted(grid)
    for a, b in zip(qs, qs[1:]):
        if (grid[a][0] - 1.25) * (grid[b][0] - 1.25) <= 0:
            lo, hi, flo = a, b, grid[a][0]
            for _ in range(6):
                mid = (lo + hi) / 2
                pm = at(mid)
                if (flo - 1.25) * (pm[0] - 1.25) <= 0:
                    hi = mid
                else:
                    lo, flo = mid, pm[0]
            return grid, mid, pm
    return grid, None, None


def entropy(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values() if v)


def pair_order(words):
    c = collections.Counter()
    for w in words:
        for i, a in enumerate(w):
            for b in w[i + 1:]:
                if a != b:
                    c[a, b] += 1
    syms = sorted({s for p in c for s in p})
    lead = {s: sum(c[s, t] - c[t, s] for t in syms) for s in syms}
    order = sorted(syms, key=lambda s: -lead[s])

    def good(o):
        rank = {s: i for i, s in enumerate(o)}
        return sum(v for (a, b), v in c.items() if rank[a] < rank[b])
    best, improved = good(order), True
    while improved:
        improved = False
        for s in list(order):
            rest = [x for x in order if x != s]
            for k in range(len(rest) + 1):
                cand = rest[:k] + [s] + rest[k:]
                g = good(cand)
                if g > best:
                    order, best, improved = cand, g, True
    return best / sum(c.values())


def one_edit(a, b):
    if a == b:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if abs(len(a) - len(b)) != 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def measures(words, seed=0):
    words = [list(w) for w in words if w][:CAP]
    uni, big, pos, joint = (collections.Counter() for _ in range(4))
    for w in words:
        for i, s in enumerate(w):
            p = "alone" if len(w) == 1 else "first" if i == 0 else "last" if i == len(w) - 1 else "mid"
            uni[s] += 1
            pos[p] += 1
            joint[s, p] += 1
            if i:
                big[w[i - 1], s] += 1
    prev = collections.Counter()
    for (a, _), v in big.items():
        prev[a] += v
    n = sum(uni.values())
    keep = {s for s, v in uni.items() if v / n >= 0.005}
    t = collections.Counter((a, b) for w in words for a, b in zip(w, w[1:])
                            if a != b and a in keep and b in keep)
    both = sum(2 * min(t[a, b], t[b, a]) for a, b in t if a < b)
    rng, obs, exp = random.Random(seed), 0, 0
    for i in range(0, len(words) - PAGE + 1, PAGE):
        s = words[i:i + PAGE]
        obs += sum(one_edit(s[j], s[j + 1]) for j in range(len(s) - 1))
        exp += sum(one_edit(s[j], s[rng.randrange(len(s))]) for j in range(len(s) - 1) for _ in range(5)) / 5
    vals = [pair_order([[s for s in w if s in keep] for w in words]),
            (entropy(uni) + entropy(pos) - entropy(joint)) / entropy(uni),
            both / (sum(t.values()) or 1),
            entropy(big) - entropy(prev),
            sum(map(len, words)) / len(words),
            sum(v for _, v in uni.most_common(5)) / n,
            ratios(["".join(w) for w in words], lags=(1,))[0],
            obs / exp]
    return dict(zip(KEYS, vals))


def bible(name, norm="NFC"):
    raw = (DL / "bible" / (name + ".xml")).read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        cur = []
        for ch in unicodedata.normalize(norm, html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in "LM":
                cur.append(ch)
            elif cur:
                words.append(cur)
                cur = []
        if cur:
            words.append(cur)
        if len(words) >= CAP * 3:
            break
    return words


def roman():
    rng, vals = random.Random(0), list(range(1, 1001))
    table = [(1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"),
             (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iiij"), (1, "i")]
    out = []
    for n in rng.choices(vals, [1 / n for n in vals], k=CAP):
        s = ""
        for v, t in table:
            while n >= v:
                s += t
                n -= v
        out.append(list(s[:-1] + "j" if s.endswith("i") and len(s) > 1 else s))
    return out


def reference_chant(rows):
    out = []
    for r in rows:
        v = re.sub(r"[34567]", "---", r["volpiano"].replace("1", "", 1))
        v = re.sub(r"[^9a-sA-S-]|[iI]", "", v)
        for word in re.split(r"-{3,}", v):
            sylls = [s.replace("-", "").lower() for s in word.split("--") if s.strip("-")]
            if sylls:
                out.append("".join(sylls))
        if len(out) >= CAP:
            break
    return out


def references(rows):
    r = {n: bible(n) for n in ("Latin", "Italian", "German", "Turkish", "Finnish", "Hungarian", "Hindi")}
    r["Hebrew"] = [[c for c in w if unicodedata.category(c)[0] == "L"] for w in bible("Hebrew", "NFD")]
    r["Vietnamese"] = bible("Vietnamese", "NFD")
    r["Korean blocks"] = [list(unicodedata.normalize("NFD", ch)) for w in bible("Korean")
                          for ch in w if "\uac00" <= ch <= "\ud7a3"]
    r["Korean words"] = [list(unicodedata.normalize("NFD", "".join(w))) for w in bible("Korean")]
    r["Roman numerals"] = roman()
    r["Chant"] = reference_chant(rows)
    r["Timm"] = [GLYPH.findall(w) for line in open(REPO / "voynich_phase6/data/timm_generated_text.txt")
                 if not line.startswith("#") for w in line.split()]
    return {k: measures(v) for k, v in r.items()}


checks, info = [], []


def check(name, target, value, deciding, digits, sd=0.0, pct=False):
    scale = 100 if pct else 1
    half = 0.5 * 10**-digits
    tol = 4 * math.sqrt(2) * sd * scale + half
    ok = abs(value * scale - target) <= tol + 1e-9
    checks.append([name, "%.*f" % (digits, target), "%.*f" % (digits + 2, value * scale),
                   "%.5f" % tol, "yes" if deciding else "no", "yes" if ok else "no"])


def note(name, value):
    info.append([name, value])


def fmt(x):
    return " ".join("%.4f" % v for v in x)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    vy, kept = voynich(), voynich(True)
    V = {L: three(ratios(vy[L])) for L in "AB"}
    for L, n in (("A", 11232), ("B", 23039)):
        check("units Voynich " + L, n, len(vy[L]), False, 0)
        note("Voynich %s lag1 lag2 mean310" % L, fmt(V[L]))
        note("braces kept: Voynich %s units lag1 lag2 mean310" % L, "%d %s" % (len(kept[L]), fmt(three(ratios(kept[L])))))
    for L, t in (("A", (1.25, 1.38, 1.28)), ("B", (1.24, 1.57, 1.29))):
        for k, lab in enumerate(("lag1", "lag2", "mean310")):
            check("Voynich %s %s" % (L, lab), t[k], V[L][k], k > 0, 2)
    raw = {k: (min(V["A"][k], V["B"][k]), max(V["A"][k], V["B"][k])) for k in (1, 2)}
    wide = {k: (0.85 * a, 1.15 * b) for k, (a, b) in raw.items()}
    check("Voynich lag2 low", 1.38, raw[1][0], True, 2)
    check("Voynich lag2 high", 1.57, raw[1][1], True, 2)
    check("Voynich mean310 low", 1.28, raw[2][0], True, 2)
    check("Voynich mean310 high", 1.29, raw[2][1], True, 2)
    for k, t, lab in ((1, (1.17, 1.81), "lag2"), (2, (1.09, 1.48), "mean310")):
        for i, side in enumerate(("low", "high")):
            check("widened %s %s" % (lab, side), t[i], wide[k][i], True, 2)
        d = raw[k][1] - raw[k][0]
        note("other reading, 15%% of the range width, %s" % lab, fmt((raw[k][0] - 0.15 * d, raw[k][1] + 0.15 * d)))

    chants, file_order, rows = chant_rows()
    note("chants with volpiano", len(chants))
    logged = {
        "word": [(2.19, 1.88, 1.56), (2.15, 1.89, 1.53), (2.08, 1.88, 1.52), (2.00, 1.87, 1.50),
                 (1.90, 1.82, 1.48), (1.79, 1.82, 1.48), (1.62, 1.78, 1.47), (1.44, 1.72, 1.47),
                 (1.24, 1.67, 1.47), (1.03, 1.62, 1.47), (0.80, 1.64, 1.50)],
        "neume": [(2.57, 2.15, 1.46), (2.41, 2.09, 1.44), (2.23, 2.03, 1.42), (2.04, 1.97, 1.40),
                  (1.82, 1.91, 1.38), (1.58, 1.85, 1.36), (1.34, 1.82, 1.34), (1.08, 1.79, 1.32),
                  (0.81, 1.78, 1.31), (0.52, 1.79, 1.30), (0.23, 1.84, 1.30)]}
    matched = {"word": (0.795, 1.25, 1.67, 1.47), "neume": (0.633, 1.26, 1.80, 1.34)}
    built = {}
    for level in ("word", "neume"):
        c = built[level] = Chant(chants, level)
        grid, q, pm = search(c, c.draws(3))
        others = [search(c, c.draws(s))[1:] for s in range(100, 100 + SEEDS)]
        sdq = statistics.stdev(o[0] for o in others)
        sd = [statistics.stdev(o[1][k] for o in others) for k in range(3)]
        note("%s sd over %d merge seeds: q lag1 lag2 mean310" % (level, SEEDS), "%.5f %s" % (sdq, fmt(sd)))
        note("%s q range over seeds" % level, fmt((min(o[0] for o in others), max(o[0] for o in others))))
        for i in range(11):
            for k, lab in enumerate(("lag1", "lag2", "mean310")):
                check("%s q=%.1f %s" % (level, i / 10, lab), logged[level][i][k], grid[i / 10][k], False, 2,
                      sd[k] if 0 < i < 10 else 0.0)
        check("%s matched q" % level, matched[level][0], q, True, 3, sdq)
        for k, lab in enumerate(("lag1", "lag2", "mean310")):
            check("%s matched %s" % (level, lab), matched[level][k + 1], pm[k], True, 2, sd[k])
        for name, p, seeds in (("seed 3", pm, None), ("other seeds", None, others)):
            got = [p] if seeds is None else [o[1] for o in seeds]
            for k, lab in ((1, "lag2"), (2, "mean310")):
                note("%s %s %s inside widened; inside raw" % (level, name, lab), "%d/%d; %d/%d" % (
                    sum(wide[k][0] <= x[k] <= wide[k][1] for x in got), len(got),
                    sum(raw[k][0] <= x[k] <= raw[k][1] for x in got), len(got)))
        inside = all(wide[k][0] <= pm[k] <= wide[k][1] for k in (1, 2))
        outside = any(not raw[k][0] <= pm[k] <= raw[k][1] for k in (1, 2))
        check("%s outcome: inside widened, outside raw (1 = yes)" % level, 1, int(inside and outside), True, 0)

    ref = references(rows)
    voy = {L: measures([GLYPH.findall(w) for w in vy[L]]) for L in "AB"}
    lo, hi = {}, {}
    for k in KEYS:
        tol = 0.15 * (max(m[k] for m in ref.values()) - min(m[k] for m in ref.values()))
        lo[k] = min(voy["A"][k], voy["B"][k]) - tol
        hi[k] = max(voy["A"][k], voy["B"][k]) + tol
        note("compare8 bounds " + k, fmt((lo[k], hi[k])))
    for n, m in ref.items():
        note("reference " + n, fmt(m[k] for k in KEYS))
    table = {"A": (85, 19, 20, 2.28, 4.11, 51, 1.25, 1.51), "B": (89, 20, 13, 2.01, 4.59, 54, 1.24, 1.19)}
    for L in "AB":
        sds = statistics.stdev(measures([GLYPH.findall(w) for w in vy[L]], s)["next word one-off"]
                               for s in range(100, 100 + SEEDS))
        for k, t in zip(KEYS, table[L]):
            check("T114 Voynich %s %s" % (L, k), t, voy[L][k], True, 0 if k in PCT else 2,
                  sds if k == "next word one-off" else 0.0, k in PCT)
        k8 = measures([GLYPH.findall(w) for w in kept[L]])
        note("braces kept: compare8 Voynich " + L, fmt(k8[k] for k in KEYS))
    cells = {"word": (0.795, (61, 1, 88, 1.77, 4.22, 71, 1.37, 1.33), "xxx..x..", 4),
             "neume": (0.633, (61, 1, 81, 1.64, 1.75, 72, 1.21, 1.27), "xxxxxx..", 2)}
    for level, (q, t, marks, score) in cells.items():
        c = built[level]
        m = measures(c.merged(c.draws(3), q))
        runs = [measures(c.merged(c.draws(s), q), s) for s in range(100, 100 + SEEDS)]
        for k, target, mark in zip(KEYS, t, marks):
            sd = statistics.stdev(r[k] for r in runs)
            check("T114 %s %s" % (level, k), target, m[k], True, 0 if k in PCT else 2, sd, k in PCT)
            check("T114 %s %s agrees (1 = yes)" % (level, k), int(mark == "."), int(lo[k] <= m[k] <= hi[k]), True, 0)
        agree = sum(lo[k] <= m[k] <= hi[k] for k in KEYS)
        check("T114 %s score of 8" % level, score, agree, True, 0)
        check("T114 %s refuted, at most 4 of 8 (1 = yes)" % level, 1, int(agree <= 4), True, 0)
        scores = collections.Counter(sum(lo[k] <= r[k] <= hi[k] for k in KEYS) for r in runs)
        note("%s score over %d other seeds (score:count)" % (level, SEEDS),
             " ".join("%d:%d" % x for x in sorted(scores.items())))

    # one unstated step changed at a time, each at q = 0 and at the matched q
    variants = {"reviewed convention": {}, "file order": {"order": file_order},
                "previous note carried across chants": {"carry": True},
                "barlines and breaks do not end a word": {"bars": False}, "partial page kept": {"partial": True}}
    for name, v in variants.items():
        for level, (q, *_) in matched.items():
            c = Chant(v.get("order", chants), level, v.get("carry", False), v.get("bars", True))
            d = c.draws(3)
            for x in (0.0, q):
                note("variant %s, %s q=%.3f: lag1 lag2 mean310" % (name, level, x),
                     fmt(three(ratios(c.merged(d, x), v.get("partial", False)))))

    for fn, head, body in (("checks.csv", ["name", "T112", "recount", "tolerance", "deciding", "pass"], checks),
                           ("values.csv", ["name", "value"], info)):
        with open(OUT / fn, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(head)
            w.writerows(body)
    bad = [c for c in checks if c[5] == "no"]
    print("checks %d, deciding %d, failed %d, deciding failed %d" % (
        len(checks), sum(c[4] == "yes" for c in checks), len(bad), sum(c[4] == "yes" for c in bad)))
    for c in bad:
        print(",".join(c))


main()
