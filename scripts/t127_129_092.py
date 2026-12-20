"""T127 clef persistence; T128 custos; T129 DFA long-range correlation; T092 -m at paragraph ends.
Usage: t127_129_092.py REPO BIBLES WORK DL"""
import math, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import vx  # noqa: E402

def adjacent(pl, same, reps=200, seed=7):
    def rate(p):
        hit = tot = 0
        for ls in p:
            for a, b in zip(ls, ls[1:]): tot += 1; hit += same(a, b)
        return hit / tot
    real = rate(pl); rnd = random.Random(seed); sh = [rate([rnd.sample(ls, len(ls)) for ls in pl]) for _ in range(reps)]
    m = sum(sh) / reps
    return real, m, real / m, (1 + sum(s >= real for s in sh)) / (reps + 1)

def dfa(x, scales=(4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256)):
    m = sum(x) / len(x); y, c = [], 0.0
    for v in x: c += v - m; y.append(c)
    pts = []
    for s in scales:
        f2 = n = 0; ts = list(range(s)); tm = (s - 1) / 2; stt = sum((t - tm) ** 2 for t in ts)
        for i in range(0, len(y) - s + 1, s):
            seg = y[i:i + s]; ym = sum(seg) / s; b = sum((t - tm) * (v - ym) for t, v in zip(ts, seg)) / stt
            f2 += sum((v - ym - b * (t - tm)) ** 2 for t, v in zip(ts, seg)) / s; n += 1
        pts.append((math.log(s), 0.5 * math.log(f2 / n)))
    xm = sum(a for a, _ in pts) / len(pts); ym = sum(b for _, b in pts) / len(pts)
    return sum((a - xm) * (b - ym) for a, b in pts) / sum((a - xm) ** 2 for a, _ in pts)

def para_lines(repo):
    """(lang, page, words, paragraph_final) for ZL paragraph lines."""
    lang, out = {}, []
    for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m: continue
        end = "<$>" in m[3]
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t).replace(",", ".")
        w = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if w: out.append((lang.get(m[1]), m[1], w, end))
    return out

def fisher_greater(a, b, c, d):
    """One-sided p that the first row's share is this high: [[a, b], [c, d]]."""
    n = a + b + c + d; r1 = a + b; c1 = a + c
    tot = math.comb(n, r1)
    return sum(math.comb(c1, k) * math.comb(n - c1, r1 - k) for k in range(a, min(r1, c1) + 1)) / tot

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1])
    PL = {L: [ls for ls in (mx.lines([p]) for p in mx.voynich_text(L)) if len(ls) >= 4] for L in "AB"}
    print("## T127: adjacent lines sharing their first glyph (clef persistence)\n\n| Text | Real | Shuffled | Ratio | p |\n|---|---:|---:|---:|---:|")
    for L in "AB":
        r, m, q, p = adjacent(PL[L], lambda a, b: a[0][0] == b[0][0]); print(f"| Voynich {L} | {r:.1%} | {m:.1%} | {q:.2f} | {p:.3f} |")
    print("\n## T128: custos, line i's end vs line i+1's start\n\n| Text | Test | Real | Shuffled | Ratio | p |\n|---|---|---:|---:|---:|---:|")
    for L in "AB":
        for lab, f in (("last glyph = next first glyph", lambda a, b: a[-1][-1] == b[0][0]),
                       ("last word's first glyph = next first glyph", lambda a, b: a[-1][0] == b[0][0])):
            r, m, q, p = adjacent(PL[L], f); print(f"| Voynich {L} | {lab} | {r:.1%} | {m:.1%} | {q:.2f} | {p:.3f} |")
    print("\n## T129: DFA exponent of the unit-length series\n\n| Text | Units | DFA alpha |\n|---|---:|---:|")
    ch = mx.sample(mx.load(), words=30000)
    series = {"Voynich A": [len(vx.glyphs(w)) for w in vx.voynich("A")], "Voynich B": [len(vx.glyphs(w)) for w in vx.voynich("B")],
              "Timm generator": [len(vx.glyphs(w)) for w in vx.timm()],
              "Chant, notes per sung word": [len(u) for p in mx.chant_text(sorted(ch, key=lambda r: (r["source"], mx.folio_key(r["folio"]), r["seq"]))) for _, u in p]}
    for n in vx.LANGS5: series[n] = [len(w) for w in vx.bible(n)[:30000]]
    for lab, x in list(series.items()):
        print(f"| {lab} | {len(x):,} | {dfa(x):.3f} |")
    xs = series["Voynich A"][:]; random.Random(1).shuffle(xs); print(f"| Voynich A shuffled (check) | {len(xs):,} | {dfa(xs):.3f} |")
    print("\n## T092: -m on paragraph-final words vs other line-final words\n\n| Language | Paragraph-final lines | -m share | Other lines | -m share | Ratio | Fisher p |\n|---|---:|---:|---:|---:|---:|---:|")
    pl = para_lines(repo)
    for L in "AB":
        fin = [w[-1] for lg, _, w, e in pl if lg == L and e]; oth = [w[-1] for lg, _, w, e in pl if lg == L and not e]
        a = sum(x.endswith("m") for x in fin); c = sum(x.endswith("m") for x in oth)
        p = fisher_greater(a, len(fin) - a, c, len(oth) - c)
        print(f"| {L} | {len(fin):,} | {a / len(fin):.1%} | {len(oth):,} | {c / len(oth):.1%} | {(a / len(fin)) / (c / len(oth)):.2f} | {p:.2g} |")
