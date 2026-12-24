"""T156-T161: line-initial glyphs, fused title words, the display first line, formulaic openings and closings.
Usage: t156_161.py REPO BIBLES WORK DL"""
import math, random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t127_129_092 import fisher_greater  # noqa: E402
from anomaly_map import headers  # noqa: E402

def voy_paras(L, sec=None):
    """Paragraphs as lists of lines of glyph tuples."""
    H = headers(vx.REPO); out, last = [], None
    for lang, pg, ws, st, _ in zl_lines(vx.REPO):
        if lang != L or (sec and H.get(pg, {}).get("I") != sec): continue
        if st or not out or pg != last: out.append([])
        out[-1].append([tuple(w) for w in ws]); last = pg
    return [p for p in out if p]

def latin_paras(n=60000, per=5, width=8):
    ws = [tuple(w) for w in vx.bible("Latin")[:n]]; out = []
    for i in range(0, len(ws) - per * width, per * width):
        out.append([ws[i + j * width:i + (j + 1) * width] for j in range(per)])
    return out

def apicius(dl):
    out = []
    for f in sorted((dl / "apicius").glob("apicius*.shtml")):
        s = f.read_text(encoding="utf-8", errors="replace")
        for p in re.findall(r"<p[^>]*>(.*?)(?=<p|</body)", s, flags=re.S | re.I):
            t = re.sub(r"<[^>]*>", " ", p).strip()
            if re.match(r"^([IVXL]+|\d+)\.", t): continue
            w = re.findall(r"[a-z]+", t.lower())
            if len(w) >= 6: out.append([tuple(x) for x in w])
    return out

def drop_test(name, units, mids, known, base):
    a = sum(u[1:] in known for u in units); b = sum(u[1:] in known for u in mids)
    p = fisher_greater(a, len(units) - a, b, len(mids) - b)
    print(f"| {name} | {len(units):,} | {a / len(units):.1%} | {len(mids):,} | {b / len(mids):.1%} | {base:.1%} | {p:.2g} |")
    return a / len(units), b / len(mids), p

def t156():
    print("## T156: is a line's first glyph detachable?\n\n| Text | Line-first words | Rest is a word | Mid-line words, same first glyph | Rest is a word | Ordinary words | p |\n|---|---:|---:|---:|---:|---:|---:|")
    res = {}
    lat = latin_paras(); lf = [("#",) + ln[0] for p in lat for ln in p[1:]]; mids = [w for p in lat for ln in p for w in ln[1:] if len(w) > 1]
    known = {w for p in lat for ln in p for w in ln[1:]}; cnt = Counter(w for p in lat for ln in p for w in ln[1:])
    base = sum(cnt[w] > 1 for w in mids) / len(mids)
    a, b, p = drop_test("Latin + flourish (control)", lf, mids, known, base); res["ctl"] = a > b and p < .01 and a > base - .10
    for L in "AB":
        P = voy_paras(L); mid = [w for p in P for ln in p for w in ln[1:]]; known = set(mid); cnt = Counter(mid)
        base = sum(cnt[w] > 1 for w in mid) / len(mid)
        lf = [ln[0] for p in P for ln in p[1:] if len(ln[0]) > 1]; firsts = Counter(w[0] for w in lf)
        mids = [w for w in mid if len(w) > 1 and w[0] in firsts]
        a, b, p = drop_test(f"Voynich {L}", lf, mids, known, base); res[L] = (a, b, p, base)
        for g, _ in firsts.most_common(4):
            drop_test(f"Voynich {L}, opening {g}", [w for w in lf if w[0] == g], [w for w in mids if w[0] == g], known, base)
    print(); return res

def splits(w, known):
    return any(w[:i] in known and w[i:] in known for i in range(2, len(w) - 1))

def t157():
    print("## T157: are paragraph-first words two words fused?\n\n| Text | Title words | Splittable | Length-matched words (mean of 200) | Draws beaten |\n|---|---:|---:|---:|---:|")
    res = {}
    lat = latin_paras(); titles = [p[0][0] + p[0][1] for p in lat]; rest = [w for p in lat for ln in p for w in ln[2 if ln is p[0] else 0:]]
    cases = [("Latin, first two words joined (control)", titles, rest, set(rest))]
    for L in "AB":
        P = voy_paras(L); allw = [w for p in P for ln in p for w in ln]; cnt = Counter(allw)
        titles = [p[0][0] for p in P]; rest = [w for p in P for i, ln in enumerate(p) for j, w in enumerate(ln) if (i, j) != (0, 0)]
        cases.append((f"Voynich {L}", titles, rest, {w for w, c in cnt.items()}))
    for name, titles, rest, known in cases:
        bylen = {}
        for w in rest: bylen.setdefault(len(w), []).append(w)
        titles = [t for t in titles if len(t) in bylen and len(t) >= 4]
        real = sum(splits(t, known - {t}) for t in titles) / len(titles); rnd = random.Random(5); draws = []
        for _ in range(200):
            s = [rnd.choice(bylen[len(t)]) for t in titles]; draws.append(sum(splits(w, known - {w}) for w in s) / len(s))
        beat = sum(real > d for d in draws) / len(draws); res[name] = (real, sum(draws) / len(draws), beat)
        print(f"| {name} | {len(titles):,} | {real:.1%} | {sum(draws) / len(draws):.1%} | {beat:.1%} |")
    print(); return res

def t158():
    print("## T158: are first-line words longer?\n\n| Text | First-line words | Mean glyphs | Lines 2+ | Mean glyphs | Difference | p |\n|---|---:|---:|---:|---:|---:|---:|")
    lat = latin_paras(); pad = [[[w + ("+",) for w in ln] if i == 0 else ln for i, ln in enumerate(p)] for p in lat]
    res = {}
    for name, P in [("Latin, first line padded (control)", pad)] + [(f"Voynich {L}", voy_paras(L)) for L in "AB"]:
        P = [p for p in P if len(p) >= 2]
        def diff(pick):
            a = [len(w) for p, k in zip(P, pick) for w in p[k][1:]]; b = [len(w) for p, k in zip(P, pick) for i, ln in enumerate(p) if i != k for w in ln[1:]]
            return sum(a) / len(a), sum(b) / len(b), len(a), len(b)
        a, b, na, nb = diff([0] * len(P)); rnd = random.Random(9); null = []
        for _ in range(1000):
            x, y, _, _ = diff([rnd.randrange(len(p)) for p in P]); null.append(x - y)
        p = (1 + sum(d >= a - b for d in null)) / 1001; res[name] = (a - b, p)
        print(f"| {name} | {na:,} | {a:.2f} | {nb:,} | {b:.2f} | {a - b:+.2f} | {p:.3f} |")
    print(); return res

def js(a, b):
    na, nb = sum(a.values()), sum(b.values()); d = 0
    for k in sorted(set(a) | set(b)):
        p, q = a[k] / na, b[k] / nb; m = (p + q) / 2
        d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
    return d / 2

def t159():
    print("## T159: do first lines use different words?\n\n| Text | Words kept | JS first vs later | Null mean | p |\n|---|---|---:|---:|---:|")
    res = {}
    cases = [("Latin (negative control)", latin_paras(), lambda w: True)]
    for L in "AB":
        P = [p for p in voy_paras(L) if len(p) >= 2]
        cases += [(f"Voynich {L}", P, lambda w: True), (f"Voynich {L}", P, lambda w: "p" not in w and "f" not in w)]
    for name, P, keep in cases:
        P = [p for p in P if len(p) >= 2]
        def score(pick):
            a, b = Counter(), Counter()
            for p, k in zip(P, pick):
                for i, ln in enumerate(p):
                    (a if i == k else b).update(w for w in ln[1:] if keep(w))
            return js(a, b)
        real = score([0] * len(P)); rnd = random.Random(4); null = [score([rnd.randrange(len(p)) for p in P]) for _ in range(200)]
        p = (1 + sum(n >= real for n in null)) / 201; kept = "all" if keep(("p",)) else "no p or f"
        res[(name, kept)] = (real, sum(null) / 200, p)
        print(f"| {name} | {kept} | {real:.3f} | {sum(null) / 200:.3f} | {p:.3f} |")
    print(); return res

def formula(name, paras, pos, strip=False):
    """paras: lists of words. pos: 0 first, -1 last."""
    def shared(ws):
        c = Counter(ws); return sum(c[w] > 1 for w in ws) / len(ws)
    f = (lambda w: w[1:] if strip and w and w[0] in ("p", "f", "t", "k") else w)
    real = shared([f(p[pos]) for p in paras]); rnd = random.Random(8)
    null = [shared([p[rnd.randrange(1, len(p) - 1)] for p in paras]) for _ in range(200)]
    pv = (1 + sum(n >= real for n in null)) / 201
    print(f"| {name} | {len(paras)} | {real:.1%} | {sum(null) / 200:.1%} | {pv:.3f} |")
    return real, sum(null) / 200, pv

def t160_161(dl):
    ap = apicius(dl); res = {}
    for tid, pos, lab in (("T160", 0, "first"), ("T161", -1, "last")):
        print(f"## {tid}: do recipe paragraphs {['open', 'close'][pos == -1]} with a formula?\n\n| Text | Paragraphs | {lab.capitalize()} word shared with another paragraph | Random position (mean of 200) | p |\n|---|---:|---:|---:|---:|")
        res[(tid, "ctl")] = formula("Apicius (control)", [p for p in ap if len(p) >= 3], pos)
        for L in "B",:
            P = [sum(p, []) for p in voy_paras(L, "S")]; P = [p for p in P if len(p) >= 3]
            res[(tid, "v")] = formula("Voynich recipes (B, star section)", P, pos)
            if pos == 0: res[(tid, "vs")] = formula("Voynich recipes, tall glyph dropped", P, pos, strip=True)
        print()
    top = Counter(p[0] for p in ap).most_common(3); bot = Counter(p[-1] for p in ap).most_common(3)
    print("Apicius commonest first words: " + ", ".join(f"{''.join(w)} {c}" for w, c in top) + "; last: " + ", ".join(f"{''.join(w)} {c}" for w, c in bot))
    P = [sum(p, []) for p in voy_paras("B", "S")]
    print("Voynich recipe commonest first words: " + ", ".join(f"{''.join(w)} {c}" for w, c in Counter(p[0] for p in P).most_common(4))
          + "; last: " + ", ".join(f"{''.join(w)} {c}" for w, c in Counter(p[-1] for p in P).most_common(4)) + "\n")
    return res

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4])
    for f in (t156, t157, t158, t159): print(f())
    print(t160_161(dl))
