"""T1578 stage 2: Parisel signatures under the conventions found in the reviewed code (own implementation, stdlib only).
usage: python3 -I -B t1578_sig2.py DL OUT REPLAY
Conventions taken from the reviewed code are marked CONV and listed in README.md (unstated-steps table).
"""
import sys, os, re, math, json, random
import xml.etree.ElementTree as ET
from collections import Counter

DL, OUT = sys.argv[1], sys.argv[2]
REPLAY = sys.argv[3]  # results/t1063/replay: ten saved self-citation texts
os.makedirs(OUT, exist_ok=True)

# CONV: grapheme inventory of the reviewed code (the paper names STA1 without listing it)
INV = ("o a q d s t k p f c ch sh ck cth cph ok ot ol or k2 t2 p2 f2 d2 s2 ch2 sh2 ckh cth2 cfh "
       "dy dl dm ds dar dal iin in ir iir iiir al am an ar ain aiin ey ed es edy eey eedy ly ry ny my ldy").split()
INV = sorted(set(INV), key=lambda g: (-len(g), g))
TOK_EVA = re.compile("|".join(map(re.escape, INV)) + "|.")
# CONV: dialect by leaf number
B_LEAVES = {26, 31, 33, 34, 39, 40, 41, 43, 46, 48, 50, 55, 66, 94, 95} | set(range(75, 85)) | set(range(103, 109)) | set(range(111, 117))
B_ONE = {"57r", "85r", "86v"}
A_LEAVES = set(range(1, 12)) | set(range(13, 26)) | {27, 28, 29, 30, 32, 35, 36, 37, 38, 42, 44, 45, 47, 49, 51, 52, 53, 54, 56, 58} | {
    87, 88, 89, 90, 93, 96, 99, 100, 101, 102}
PUB = {"A": dict(es=71.0, mi=.5856, se=3, ee=3, r2=.863, cv=1.45, words=9892, shape="Zipfian"),
       "B": dict(es=64.3, mi=.4980, se=3, ee=7, r2=.805, cv=1.53, words=19640, shape="Intermediate")}
SIZES = (200, 1000)


def load_ms(path):
    page, by = None, {}
    for raw in open(path, encoding="utf-8"):
        raw = raw.rstrip("\n")
        h = re.match(r"^<(f\d+[rv]\d?)[\.\w]*>", raw)
        if h:
            page = re.sub(r"(\d+[rv])\d*$", r"\1", h.group(1))
            continue
        if raw.startswith("#") or not raw.strip():
            continue
        m = re.match(r"^<([^>]+)>\s+(.*)", raw)
        if not m:
            continue
        body = m.group(2).replace("<->", ".")
        t = re.match(r"(f\d+[rv])", m.group(1))
        if t:
            page = t.group(1)
        if page is None:
            continue
        ws = [re.sub(r"[{}$!?*%=,]", "", x.strip()) for x in re.split(r"[.\s]+", body)]
        ws = [w for w in ws if len(w) > 1 and w.isalpha()]
        if ws:
            by.setdefault(page, []).append(ws)
    out = {"A": [], "B": []}
    for page in sorted(by):
        n = int(page[1:-1])
        L = "A" if n in A_LEAVES else ("B" if (n in B_LEAVES or page[1:] in B_ONE) else None)
        if L:
            out[L] += [(n, s) for s in by[page] if len(s) >= 2]
    return out


_cache = {}


def ends(w, tok):
    if tok is None:
        if w not in _cache:
            t = TOK_EVA.findall(w)
            _cache[w] = (t[0], t[-1])
        return _cache[w]
    t = tok(w)
    return t[0], t[-1]


def info(E):
    pairs = Counter((a[1], b[0]) for s in E for a, b in zip(s, s[1:]))
    n = sum(pairs.values())
    if not n:
        return 0.0
    c, t = Counter(), Counter()
    for (a, b), k in pairs.items():
        c[a] += k
        t[b] += k
    h = -sum(v / n * math.log2(v / n + 1e-15) for v in t.values())
    return max(h + sum(k / n * math.log2(k / c[a] + 1e-15) for (a, _), k in pairs.items()), 0.0)


def fit_r2(freqs):
    f = sorted(freqs, reverse=True)
    k = len(f)
    xs = [math.log(i + 1) for i in range(k)]
    ys = [math.log(v + 1e-10) for v in f]
    mx, my = sum(xs) / k, sum(ys) / k
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    ssr = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    sst = sum((y - my) ** 2 for y in ys)
    m = sum(f) / k
    cv = (sum((v - m) ** 2 for v in f) / k) ** 0.5 / m
    return 1 - ssr / sst, cv


def measure(sents, tok=None, shuffles=3):
    E = [[ends(w, tok) for w in s] for s in sents]
    first = Counter(a for s in E for a, _ in s)
    last = Counter(b for s in E for _, b in s)
    kind = {g: ("s" if first[g] > 2 * last[g] else "e" if last[g] > 2 * first[g] else "") for g in set(first) | set(last)}
    bounds = [(a[1], b[0]) for s in E for a, b in zip(s, s[1:])]
    r2, cv = fit_r2(list(first.values()))
    rnd = random.Random(0)
    nulls = [info([rnd.sample(s, len(s)) for s in E]) for _ in range(shuffles)]
    return dict(words=sum(map(len, sents)),
                es=100 * sum(kind[a] == "e" and kind[b] == "s" for a, b in bounds) / len(bounds),
                se=sum((first[g] + 1) / (last[g] + 1) > 100 for g in kind),
                ee=sum((last[g] + 1) / (first[g] + 1) > 100 for g in kind),
                mi=info(E), null=sum(nulls) / len(nulls), r2=r2, cv=cv,
                shape="Zipfian" if r2 > .85 and cv > .8 else "Plateau" if cv < .5 else "Intermediate")


def mean(v):
    return sum(v) / len(v)


def mode(shapes):
    return max(sorted(set(shapes)), key=shapes.count)


def combine(ms, whole=None):
    both = [whole] if whole else ms
    return dict(es=mean([m["es"] for m in ms]), mi=mean([m["mi"] for m in ms]), null=mean([m["null"] for m in ms]),
                r2=mean([m["r2"] for m in ms]), cv=mean([m["cv"] for m in ms]), shape=mode([m["shape"] for m in ms]),
                both=mean([m["se"] > 0 and m["ee"] > 0 for m in both]) >= .5,
                se=mean([m["se"] for m in both]), ee=mean([m["ee"] for m in both]), runs=len(ms))


def checks(g, ref):
    return dict(s1=max(ref["es"] - 15, 50) <= g["es"] <= min(ref["es"] + 15, 98), s2=g["both"] == ref["both"],
                s3=max(.1, ref["mi"] * .5) <= g["mi"] <= ref["mi"] * 2,
                s4=g["shape"] != "Plateau" if ref["shape"] != "Plateau" else g["shape"] == "Plateau")


def literal(g, dial):
    """the paper's own printed criteria (Table 1), fixed constants, no size matching"""
    es_lo, es_hi, mi_lo = (56, 86, .29) if dial == "A" else (50, 79, .25)
    return dict(s1=es_lo <= g["es"] <= es_hi, s2=bool(g["both"]), s3=g["mi"] >= mi_lo, s4=g["shape"] != "Plateau")


def count(c):
    return sum(c.values())


def pieces(sents, k=10):
    n = len(sents) // k
    return [sents[i * n:len(sents) if i == k - 1 else (i + 1) * n] for i in range(k)]


def runs(sents, n):
    out, cur, c = [], [], 0
    for s in sents:
        cur.append(s)
        c += len(s)
        if c >= n:
            out.append(cur)
            cur, c = [], 0
    return out


def native(sents, tok=None):
    return combine([measure(p, tok=tok) for p in pieces(sents)], measure(sents, tok=tok))


def sized(sents, n, tok=None):
    return combine([measure(r, tok=tok) for r in runs(sents, n)])


def clean(lines):
    return [s for l in lines if len(s := [w for w in l if len(w) > 1 and w.isalpha()]) >= 2]


def head(sents, n):
    out, c = [], 0
    for s in sents:
        if c >= n:
            break
        out.append(s)
        c += len(s)
    return out


def rnd_shuffled(sents, seed):
    rnd = random.Random(seed)
    return [rnd.sample(s, len(s)) for s in sents]


def bible(name):
    root = ET.parse(os.path.join(DL, "bible", name + ".xml"))
    verses = ["".join(s.itertext()) for s in root.iter("seg")]
    return head(clean([re.findall(r"[^\W\d_]+", v.lower()) for v in verses]), 21000)


def timm():
    lines = []
    for ln in open(os.path.join(DL, "timm", "timm_generated_text.txt"), encoding="utf-8"):
        if ln.startswith("#") or not ln.strip():
            continue
        lines.append(ln.split())
    return clean(lines)


def main():
    V = load_ms(os.path.join(DL, "t458_currier_signatures", "repo", "RF1b-e.txt"))
    text = {L: [s for _, s in V[L]] for L in "AB"}
    R = {"gate": {}}
    ref_native = {L: native(text[L]) for L in "AB"}
    ok = True
    for L in "AB":
        m, p = ref_native[L], PUB[L]
        n = sum(map(len, text[L]))
        row = dict(words=n, words_pub=p["words"], es=round(m["es"], 1), es_pub=p["es"], mi=round(m["mi"], 4), mi_pub=p["mi"],
                   se=m["se"], ee=m["ee"], se_pub=p["se"], ee_pub=p["ee"], r2=round(m["r2"], 3), r2_pub=p["r2"],
                   cv=round(m["cv"], 2), cv_pub=p["cv"], shape=m["shape"], shape_pub=p["shape"], sentences=len(text[L]))
        row["ok"] = (n == p["words"] and abs(m["es"] - p["es"]) <= .05 and abs(m["mi"] - p["mi"]) <= .00005 and
                     abs(m["r2"] - p["r2"]) <= .0005 and abs(m["cv"] - p["cv"]) <= .005 and m["shape"] == p["shape"])
        row["se_ee_whole_corpus"] = [measure(text[L])["se"], measure(text[L])["ee"]]
        R["gate"][L] = row
    R["gate_pass"] = all(R["gate"][L]["ok"] for L in "AB")
    # references per size
    refs = {L: {"native": ref_native[L], **{n: sized(text[L], n) for n in SIZES}} for L in "AB"}
    R["refs"] = {L: {str(k): v for k, v in refs[L].items()} for L in "AB"}

    def scores(sents, L, tok=None):
        s = head(sents, PUB[L]["words"])
        out = {}
        g = native(s, tok)
        c = checks(g, refs[L]["native"])
        out["native"] = dict(g, checks=c, count=count(c))
        for n in SIZES:
            g = sized(s, n, tok)
            c = checks(g, refs[L][n])
            lit = literal(g, L)
            out[str(n)] = dict(g, checks=c, count=count(c), literal=lit, literal_count=count(lit))
        return out

    R["bibles"] = {}
    BIB = {}
    for name in ("Latin", "Italian", "German"):
        BIB[name] = bible(name)
        for L in "AB":
            R["bibles"]["%s|%s" % (name, L)] = scores(BIB[name], L, tok=list)
    R["shuffled"] = {L: scores(rnd_shuffled(text[L], 458), L) for L in "AB"}
    R["voynich"] = {}
    for L in "AB":
        for n in SIZES:
            for side in (0, 1):
                a = [s for f, s in V[L] if f % 2 == side]
                b = [s for f, s in V[L] if f % 2 != side]
                g, r = sized(a, n), sized(b, n)
                c = checks(g, r)
                R["voynich"]["%s|%d|%s" % (L, n, "even" if side == 0 else "odd")] = dict(g, checks=c, count=count(c), literal_count=count(literal(g, L)))
    T = timm()
    R["timm_seed19"] = {L: scores(T, L) for L in "AB"}
    R["timm_words"] = sum(map(len, T))
    R["timm10"] = {}
    rep = REPLAY
    for seed in (19, 1, 2, 3, 4, 5, 6, 7, 8, 9):
        lines = [["".join(w) for w in json.loads(l)] for l in open(os.path.join(rep, "selfcite_seed%d.lines.jsonl" % seed))]
        sd = clean(lines)
        R["timm10"][str(seed)] = {L: scores(sd, L) for L in "AB"}
        R["timm10"][str(seed)]["words"] = sum(map(len, sd))
        R["timm10"][str(seed)]["one_piece"] = measure(sd)
        if seed == 19:
            R["seed19_equals_archive_text"] = [" ".join(l) for l in sd] == [" ".join(l) for l in T]
    R["one_piece"] = {"Voynich A": measure(text["A"]), "Voynich B": measure(text["B"]), "Voynich A+B": measure(text["A"] + text["B"]),
                      "timm19": measure(T)}
    for name, s in BIB.items():
        R["one_piece"][name] = measure(s, tok=list)
    json.dump(R, open(os.path.join(OUT, "stage2_signatures.json"), "w"), sort_keys=True, indent=1, default=bool)


main()
