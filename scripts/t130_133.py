"""T130 line-initial glyph avoidance off paragraph starts; T131 -m by line length; T132 odd vs even
lines; T133 odd vs even words. Usage: t130_133.py REPO BIBLES WORK DL"""
import math, random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def zl_lines(repo):
    """(lang, page, glyph-word list, paragraph_start, paragraph_end)."""
    lang, out = {}, []
    for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")  # keep ligature glyphs
        w = [vx.glyphs(x) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if w: out.append((lang.get(m[1]), m[1], w, start, end))
    return out

def js(a, b):
    ks = set(a) | set(b); na, nb = sum(a.values()), sum(b.values()); d = 0
    for k in ks:
        p, q = a[k] / na, b[k] / nb; m = (p + q) / 2
        d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
    return d / 2

def split_test(groups, reps=200, seed=3):
    """groups: list of lists of items (Counters); real split = odd vs even index."""
    def score(assign):
        a, b = Counter(), Counter()
        for g, s in zip(groups, assign):
            for x, side in zip(g, s): (a if side else b).update(x)
        return js(a, b)
    real = score([[i % 2 == 0 for i in range(len(g))] for g in groups]); rnd = random.Random(seed); sh = []
    for _ in range(reps):
        sh.append(score([[rnd.random() < 0.5 for _ in g] for g in groups]))
    sh.sort(); m = sum(sh) / reps
    return real, m, real / m, sum(s < real for s in sh) / reps

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); Z = zl_lines(Path(sys.argv[1]))
    print("## T130: adjacent non-initial lines sharing their first glyph\n\n| Language | Pairs | Real | Shuffled | Ratio | Lower-tail p |\n|---|---:|---:|---:|---:|---:|")
    for L in "AB":
        paras, cur = [], []
        for lg, pg, w, st, en in Z:
            if lg != L: continue
            if st or (cur and cur[-1][0] != pg): paras.append(cur); cur = []
            cur.append((pg, w))
        paras.append(cur); runs = [[w for _, w in p[1:]] for p in paras if len(p) >= 4]
        def rate(rs_):
            h = t = 0
            for r in rs_:
                for a, b in zip(r, r[1:]): t += 1; h += a[0][0] == b[0][0]
            return h / t, t
        real, n = rate(runs); rnd = random.Random(9); sh = [rate([rnd.sample(r, len(r)) for r in runs])[0] for _ in range(200)]
        m = sum(sh) / 200; p = (1 + sum(s <= real for s in sh)) / 201
        print(f"| {L} | {n:,} | {real:.1%} | {m:.1%} | {real / m:.2f} | {p:.3f} |")
    print("\n## T131: B -m share of last words, paragraph-final vs other lines, by words per line\n\n| Words per line | Final lines | -m | Other lines | -m | Ratio |\n|---|---:|---:|---:|---:|---:|")
    for lab, lo, hi in (("<= 6", 1, 6), ("7-9", 7, 9), ("10+", 10, 99)):
        f = [w for lg, _, w, _, en in Z if lg == "B" and en and lo <= len(w) <= hi]; o = [w for lg, _, w, _, en in Z if lg == "B" and not en and lo <= len(w) <= hi]
        a = sum(w[-1][-1] == "m" for w in f) / max(1, len(f)); b = sum(w[-1][-1] == "m" for w in o) / max(1, len(o))
        print(f"| {lab} | {len(f):,} | {a:.1%} | {len(o):,} | {b:.1%} | {a / b if b else float('nan'):.2f} |")
    print("\n## T132/T133: JS divergence, odd vs even, against random two-way splits\n\n| Language | Test | Real | Split mean | Ratio | Percentile |\n|---|---|---:|---:|---:|---:|")
    for L in "AB":
        pages = {}
        for lg, pg, w, st, en in Z:
            if lg == L: pages.setdefault(pg, []).append((w, st))
        lines_g = [[Counter(g for x in w for g in x) for w, st in ls if not st] for ls in pages.values()]
        r, m, q, pc = split_test(lines_g); print(f"| {L} | odd vs even lines | {r:.5f} | {m:.5f} | {q:.2f} | {pc:.0%} |")
        words_g = [[Counter(x) for x in w[1:-1]] for ls in pages.values() for w, _ in ls if len(w) >= 4]
        r, m, q, pc = split_test(words_g); print(f"| {L} | odd vs even words | {r:.5f} | {m:.5f} | {q:.2f} | {pc:.0%} |")
