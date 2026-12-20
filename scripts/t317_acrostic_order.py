"""T317: is the T316 line-start link an ordered acrostic, or local style shared by nearby lines? A and B.
Usage: t317_acrostic_order.py REPO BIBLES WORK DL"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t316_acrostic import paragraphs, plant  # noqa: E402

NSHUF, THRESH, WIN, NDRIFT = 500, 3.0, 3, 5


def lev(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        c = [i]
        for j, y in enumerate(b, 1): c.append(min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (x != y)))
        p = c
    return p[-1]


def mi(paras, lag):
    c = collections.Counter(); a = collections.Counter(); b = collections.Counter()
    for p in paras:
        for i in range(len(p) - lag):
            u, v = p[i][0], p[i + lag][0]
            if u[0] != v[0] and lev(u, v) > 2: c[(u[0], v[0])] += 1; a[u[0]] += 1; b[v[0]] += 1
    n = sum(c.values())
    return sum(k / n * math.log2(k * n / (a[x] * b[y])) for (x, y), k in c.items()) if n else 0.0, n


def score(paras, seed):
    m1, n1 = mi(paras, 1); m2, n2 = mi(paras, 2); r = random.Random(seed); d1 = []; dd = []
    for _ in range(NSHUF):
        sh = []
        for p in paras:
            q = p[:]; r.shuffle(q); sh.append(q)
        x1, x2 = mi(sh, 1)[0], mi(sh, 2)[0]; d1.append(x1); dd.append(x1 - x2)
    z = lambda o, ns: (o - statistics.mean(ns)) / (statistics.stdev(ns) or 1e-9)
    return dict(m1=m1, m2=m2, n1=n1, n2=n2, z1=z(m1, d1), zd=z(m1 - m2, dd))


def local_style(paras, seed):
    """Each line's first glyph replaced by the first glyph of the first word of another line within WIN lines in the same paragraph."""
    r = random.Random(seed); out = []
    for p in paras:
        q = []
        for i, l in enumerate(p):
            js = [j for j in range(max(0, i - WIN), min(len(p), i + WIN + 1)) if j != i]
            g = p[r.choice(js)][0][0]; q.append([(g,) + tuple(l[0][1:])] + l[1:])
        out.append(q)
    return out


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); dl = Path(sys.argv[4])
    rows = zl_lines(repo); letters = list("".join(pliny(dl, range(20, 28))))
    print("## T317: ordered acrostic or local style at line starts?\n")
    print(f"Lines inside a paragraph, first line dropped. Pairs of lines {{1, 2}} apart whose first glyphs differ and whose first words are more than 2 edits apart. "
          f"z1: mutual information at lag 1 against lines shuffled within paragraph ({NSHUF} times; the T316 measure without near-copies). "
          f"zd: lag-1 minus lag-2 information against the same null (an acrostic links neighbors far more than lines two apart; shared style links both). "
          f"Local-style control: each first glyph replaced by that of a line within {WIN} lines, {NDRIFT} seeds.\n")
    print("| Text | Pairs lag 1 / 2 | MI lag 1 | MI lag 2 | z1 | zd |\n|---|---:|---:|---:|---:|---:|")
    ok = True; v = {}
    for lang in ("A", "B"):
        paras = paragraphs(rows, lang)
        for name, p, s, kind in [(f"{lang} planted", plant(paras, 0, letters, 7, 0.0), 7, "pos"), (f"{lang} planted, 20% lines unchanged", plant(paras, 0, letters, 8, 0.2), 8, "pos")] + \
                [(f"{lang} local style, seed {g}", local_style(paras, g), g, "neg") for g in range(1, NDRIFT + 1)] + [(f"Voynich {lang}", paras, 9, "v")]:
            sc = score(p, s); print(f"| {name} | {sc['n1']} / {sc['n2']} | {sc['m1']:.4f} | {sc['m2']:.4f} | {sc['z1']:.2f} | {sc['zd']:.2f} |", flush=True)
            if kind == "pos": ok &= sc["zd"] >= THRESH
            elif kind == "neg": ok &= sc["zd"] < THRESH
            else: v[lang] = sc
    print(f"\n- Controls (planted zd >= {THRESH}, every local-style seed zd < {THRESH}): {'pass' if ok else 'FAIL'}")
    print("- Voynich: " + ", ".join(f"{l} z1 {s['z1']:.2f}, zd {s['zd']:.2f}" for l, s in v.items()))
    print(f"- Verdict: {'control-failed' if not ok else 'supported' if any(s['zd'] >= THRESH for s in v.values()) else 'explained-by-control'}")
