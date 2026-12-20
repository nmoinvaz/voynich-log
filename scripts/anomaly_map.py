"""Per-word anomaly scores for the Voynich running text (ZL), written as JSON for the heat map page.
Usage: anomaly_map.py REPO BIBLES WORK DL OUT.json"""
import json, math, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402

SECTION = {"H": "Herbal", "A": "Astronomical", "Z": "Zodiac", "B": "Biological", "C": "Cosmological",
           "P": "Pharmaceutical", "S": "Recipes", "T": "Text only"}

def headers(repo):
    out = {}
    for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: out[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
    return out

def one_off(a, b):
    if a == b or abs(len(a) - len(b)) > 1: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))

def rep_score(line, i):
    w = line[i]
    if i and line[i - 1] == w: return 2
    return 1 if any(one_off(w, x) for x in line[max(0, i - 3):i]) else 0

def ratio(num, den, k, vocab):  # log2 of smoothed shares
    n, d = sum(num.values()), sum(den.values())
    return math.log2(((num[k] + .5) / (n + .5 * vocab)) / ((den[k] + .5) / (d + .5 * vocab)))

def build(repo):
    vx.setup(repo, sys.argv[4]); H = headers(repo); rows = [r for r in zl_lines(repo) if r[0] in ("A", "B")]
    lines = []  # (lang, page, words as tuples, classes)
    for lang, pg, ws, st, en in rows:
        ws = [tuple(w) for w in ws]; c = ["M"] * len(ws)
        c[0] = "P" if st else "S"
        if len(ws) > 1: c[-1] = "Q" if en else "E"
        lines.append((lang, pg, ws, c))
    model = {}
    for L in "AB":
        ls = [x for x in lines if x[0] == L]
        first, last, junc, big = defaultdict(Counter), defaultdict(Counter), Counter(), Counter()
        for _, _, ws, c in ls:
            for w, k in zip(ws, c):
                first[k][w[0]] += 1; last[k][w[-1]] += 1
                g = ("^",) + w + ("$",); big.update(zip(g, g[1:]))
            junc.update((a[-1], b[0]) for a, b in zip(ws, ws[1:]))
        gl = {g for w in (w for x in ls for w in x[2]) for g in w}; V = len(gl) + 2
        ja, jb, jn = Counter(), Counter(), sum(junc.values())
        for (a, b), n in junc.items(): ja[a] += n; jb[b] += n
        un = Counter()
        for (a, b), n in big.items(): un[a] += n
        def odd(w):
            g = ("^",) + w + ("$",)
            return sum(-math.log2((big[(a, b)] + .5) / (un[a] + .5 * V)) for a, b in zip(g, g[1:])) / len(g[1:])
        def pos(w, k):
            if k == "M": return None
            return ratio(first[k], first["M"], w[0], V) if k in "PS" else ratio(last[k], last["M"], w[-1], V)
        def pmi(a, b):
            return math.log2((junc[(a, b)] + .5) * (jn + .5 * V * V) / ((ja[a] + .5 * V) * (jb[b] + .5 * V)) * jn / (jn + .5 * V * V))
        model[L] = (odd, pos, pmi)
    words = defaultdict(list)  # page -> lines of [word, class, pos, junc, rep, odd]
    for lang, pg, ws, c in lines:
        odd, pos, pmi = model[lang]
        words[pg].append([["".join(w), k, pos(w, k), None if i == 0 else pmi(ws[i - 1][-1], w[0]),
                           rep_score(ws, i), odd(w)] for i, (w, k) in enumerate(zip(ws, c))])
    mo = {L: sum(t[5] for pg in words for ln in words[pg] for t in ln if H[pg].get("L") == L) /
          sum(1 for pg in words for ln in words[pg] for t in ln if H[pg].get("L") == L) for L in "AB"}
    for pg in words:
        for ln in words[pg]:
            for t in ln: t[5] -= mo[H[pg]["L"]]
    rnd = random.Random(1); folios = []
    for pg in sorted(words, key=lambda p: (int(re.match(r"f(\d+)", p)[1]), p)):
        ls = words[pg]; toks = [t for ln in ls for t in ln]
        obs = sum(t[4] > 0 for t in toks) / len(toks); flat = [tuple(vx.glyphs(t[0])) for t in toks]; sh = 0  # glyphs, as observed
        for _ in range(20):
            rnd.shuffle(flat); it = iter(flat); sl = [[next(it) for _ in ln] for ln in ls]
            sh += sum(rep_score(ln, i) > 0 for ln in sl for i in range(len(ln))) / len(toks) / 20
        pv = [t[2] for t in toks if t[2] is not None]; jv = [t[3] for t in toks if t[3] is not None]
        h = H[pg]
        folios.append({"f": pg, "lang": h.get("L"), "hand": h.get("H"), "sec": SECTION.get(h.get("I"), h.get("I")),
                       "quire": h.get("Q"), "n": len(toks),
                       "pos": sum(pv) / len(pv) if pv else 0, "junc": sum(jv) / len(jv) if jv else 0,
                       "rep": math.log2((obs + .005) / (sh + .005)), "repobs": obs, "repexp": sh,
                       "odd": sum(t[5] for t in toks) / len(toks),
                       "lines": [[[t[0], t[1]] + [None if x is None else round(x, 2) for x in t[2:4]] + [t[4], round(t[5], 2)]
                                  for t in ln] for ln in ls]})
    return folios, edge_stats(lines), place_stats(lines)

def edge_stats(lines):
    out = {}
    for L in "AB":
        pages = defaultdict(list)
        for lang, pg, ws, _ in lines:
            if lang == L: pages[pg].append(ws)
        def mi(pairs):
            n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); ab = Counter(pairs)
            return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())
        real = mi([(a[-1], b[0]) for ls in pages.values() for ws in ls for a, b in zip(ws, ws[1:])]); sh = 0
        for s in range(5):
            r = random.Random(s); tot = []
            for ls in pages.values():
                fl = [w for ws in ls for w in ws]; r.shuffle(fl); it = iter(fl)
                tot += [p for ws in ls for p in (lambda x: zip(x, x[1:]))([next(it) for _ in ws])]
            sh += mi([(a[-1], b[0]) for a, b in tot]) / 5
        out[L] = {"real": real, "excess": real - sh}
    return out

def place_stats(lines):
    out = {}
    for L in "AB":
        f = defaultdict(Counter)
        for lang, _, ws, c in lines:
            if lang != L: continue
            for w, k in zip(ws, c): f[k][w[0] if k in "PSM" else w[-1]] += 1
        def share(k, g): return f[k][g] / sum(f[k].values())
        out[L] = {"para_p": share("P", "p"), "mid_p": share("M", "p"), "start_q": share("S", "q"), "mid_q": share("M", "q")}
    return out

if __name__ == "__main__":
    folios, edges, place = build(Path(sys.argv[1]))
    json.dump({"folios": folios, "edges": edges, "place": place}, open(sys.argv[5], "w"), separators=(",", ":"))
    for L in "AB":
        print(L, {k: round(v, 3) for k, v in edges[L].items()}, {k: round(v, 3) for k, v in place[L].items()})
    print(len(folios), "folios", sum(f["n"] for f in folios), "words")
    for k in ("pos", "junc", "rep", "odd"):
        top = sorted(folios, key=lambda f: -f[k])[:4]
        print(k, [(f["f"], round(f[k], 2)) for f in top])
    print("rep obs/exp", round(sum(f["repobs"] * f["n"] for f in folios) / sum(f["n"] for f in folios), 3),
          round(sum(f["repexp"] * f["n"] for f in folios) / sum(f["n"] for f in folios), 3))
