"""T430: does the junction act on pen strokes?
Scribe's process tested: the pen leads (STRUCTURE, how-1). Where the last stroke of a word leaves the pen (below the line,
high, on the baseline) suggests how the next word begins (a curve, a tall stem, another straight stroke). If so, a few stroke
classes hold most of the junction (last glyph -> next word's first glyph, in-line spaces only). A choice read off a table works
on exact glyphs, and fixed classes then hold no more of it than random classes of the same sizes.
Classes were fixed before any junction number was computed:
- pen: from the glyph shapes of Landini's EVA Hand 1 font (voynich.nu EVA2.ttf). Exit: descender y l m, high n o s d,
  baseline r e a k t. Entry: curve o ch sh d a y s cth ckh cph e, tall k t p f, other straight q l r.
- Stolfi: his glyph classes. Ends: circles o a y, dealers d l r s, finals n m, bench e, gallows k t. Starts: circles, dealers,
  benches ch sh e, gallows k t p f, platform gallows cth ckh cph, q.
Glyphs seen >= 40 times on their side in ZL; other pairs are dropped.
S = excess MI of the class pairs / excess MI of the glyph pairs; excess over T328's null (right glyphs permuted within page and
right-word-is-last-in-line, 50x). p = share of 1,000 random partitions with the same class sizes whose S >= the real S.
Rule: class-led if p < .005 in ZL and IT2a; refuted if the real S is at or below the random median in both; else undecided.
Controls: synthetic pairs (the real pair count, end glyphs from the real end shares) with the next first glyph drawn from a
random table from the end's class to the start's class (class-led; within a start class the real shares) or from the end glyph
to the start glyph (identity-led), strength set so their MI matches the real excess MI; class-led must reach p < .005 in >= 9 of
10 runs and identity-led in <= 1 of 10, for each partition. Run 1 (t430_run1_control_bug.md) keyed class-led on the end's
class but moved single start glyphs, so it did not test class-to-class; the Voynich rows do not depend on the control.
Exploratory: the 3 x 3 classes a greedy merge finds best, to compare with the shapes.
Usage: t430_stroke_junction.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t328_gap_junction as T  # noqa: E402

NPERM, NRAND, NCTL, SEED = 50, 1000, 10, 430
ENDS = "y n l r o s d m e k t a".split()
STARTS = "o ch q sh d a l k y s t r cth ckh p cph e f".split()
PEN = ({**dict.fromkeys("y l m".split(), "descender"), **dict.fromkeys("n o s d".split(), "high"), **dict.fromkeys("r e a k t".split(), "baseline")},
       {**dict.fromkeys("o ch sh d a y s cth ckh cph e".split(), "curve"), **dict.fromkeys("k t p f".split(), "tall"), **dict.fromkeys("q l r".split(), "other")})
STOLFI = ({**dict.fromkeys("o a y".split(), "circle"), **dict.fromkeys("d l r s".split(), "dealer"), "n": "final", "m": "final", "e": "bench", "k": "gallows", "t": "gallows"},
          {**dict.fromkeys("o a y".split(), "circle"), **dict.fromkeys("d l r s".split(), "dealer"), **dict.fromkeys("ch sh e".split(), "bench"),
           **dict.fromkeys("k t p f".split(), "gallows"), **dict.fromkeys("cth ckh cph".split(), "platform"), "q": "q"})
PARTS = {"pen strokes": PEN, "Stolfi classes": STOLFI}
FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
EI, SI = {g: i for i, g in enumerate(ENDS)}, {g: j for j, g in enumerate(STARTS)}


def table(A, B):
    t = [[0] * len(STARTS) for _ in ENDS]
    for a, b in zip(A, B): t[a][b] += 1
    return t


def mi(t):
    n = sum(map(sum, t)); r = [sum(x) for x in t]; c = [sum(col) for col in zip(*t)]
    return sum(v / n * math.log(v * n / (r[i] * c[j])) for i, row in enumerate(t) for j, v in enumerate(row) if v)


def agg(t, rm, cm, nr, nc):
    a = [[0] * nc for _ in range(nr)]
    for i, row in enumerate(t):
        ai = a[rm[i]]
        for j, v in enumerate(row): ai[cm[j]] += v
    return a


def excess(tabs, rm, cm, nr, nc):
    v = [mi(agg(t, rm, cm, nr, nc)) for t in tabs]
    return v[0] - statistics.mean(v[1:])


def maps(part):
    e, s = part; el, sl = sorted(set(e.values())), sorted(set(s.values()))
    return [el.index(e[g]) for g in ENDS], [sl.index(s[g]) for g in STARTS], len(el), len(sl)


def tables(P, rnd, strata=True):
    A = [EI[p[3]] for p in P]; B = [SI[p[4]] for p in P]; out = [table(A, B)]
    st = collections.defaultdict(list)
    for i, p in enumerate(P): st[(p[1], p[2]) if strata else 0].append(i)
    for _ in range(NPERM):
        nb = B[:]
        for idx in st.values():
            v = [B[i] for i in idx]; rnd.shuffle(v)
            for i, x in zip(idx, v): nb[i] = x
        out.append(table(A, nb))
    return out


def score(tabs, part, rnd):
    rm, cm, nr, nc = maps(part); full = excess(tabs, list(range(len(ENDS))), list(range(len(STARTS))), len(ENDS), len(STARTS))
    s = excess(tabs, rm, cm, nr, nc) / full; rs = []
    for _ in range(NRAND):
        r2, c2 = rm[:], cm[:]; rnd.shuffle(r2); rnd.shuffle(c2); rs.append(excess(tabs, r2, c2, nr, nc) / full)
    rs.sort()
    return dict(full=full, S=s, med=statistics.median(rs), q995=rs[int(.995 * len(rs))], p=(1 + sum(x >= s for x in rs)) / (1 + len(rs)))


def synth(P, part, kind, target, rnd):
    """Pairs with the end glyph drawn from the real end shares and the start from a random table: class-led keys the end's class
    and moves only the start's class (within it, starts keep their real shares); identity-led keys the end glyph and moves each start."""
    rm, cm, nr, nc = maps(part); ce = collections.Counter(EI[p[3]] for p in P); cs = collections.Counter(SI[p[4]] for p in P)
    n = len(P); pe = [ce[i] / n for i in range(len(ENDS))]; m = [cs[j] / n for j in range(len(STARTS))]
    keys = nr if kind == "class-led" else len(ENDS); key = (lambda i: rm[i]) if kind == "class-led" else (lambda i: i)
    Z = [[rnd.gauss(0, 1) for _ in range(nc)] for _ in range(keys)] if kind == "class-led" else [[rnd.gauss(0, 1) for _ in STARTS] for _ in range(keys)]
    zc = (lambda k, j: Z[k][cm[j]]) if kind == "class-led" else (lambda k, j: Z[k][j])

    def cond(beta):
        out = []
        for k in range(keys):
            w = [m[j] * math.exp(beta * zc(k, j)) for j in range(len(STARTS))]; s = sum(w); out.append([x / s for x in w])
        return out

    def exact(beta):
        c = cond(beta); ps = [sum(pe[i] * c[key(i)][j] for i in range(len(ENDS))) for j in range(len(STARTS))]
        return sum(pe[i] * c[key(i)][j] * math.log(c[key(i)][j] / ps[j]) for i in range(len(ENDS)) for j in range(len(STARTS)))

    lo, hi = 0.0, 4.0
    for _ in range(40):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if exact(mid) < target else (lo, mid)
    c = cond((lo + hi) / 2); out = []
    for i in rnd.choices(range(len(ENDS)), pe, k=n):
        out.append(("syn", 0, False, ENDS[i], STARTS[rnd.choices(range(len(STARTS)), c[key(i)])[0]]))
    return out


def greedy(tabs, side):
    """Merge glyphs on one side (the other kept whole) two at a time, keeping the most excess MI, down to 3 classes."""
    n = len(ENDS) if side == "end" else len(STARTS); names = ENDS if side == "end" else STARTS; m = list(range(n))
    other = list(range(len(STARTS) if side == "end" else len(ENDS)))
    while len(set(m)) > 3:
        best = None
        for a in sorted(set(m)):
            for b in sorted(set(m)):
                if a < b:
                    t = [a if x == b else x for x in m]; lab = sorted(set(t)); t = [lab.index(x) for x in t]
                    v = excess(tabs, t, other, len(lab), len(other)) if side == "end" else excess(tabs, other, t, len(other), len(lab))
                    if best is None or v > best[0]: best = (v, t)
        m = best[1]
    return [" ".join(names[i] for i in range(n) if m[i] == k) for k in sorted(set(m))]


if __name__ == "__main__":
    repo, out = Path(sys.argv[1]), Path(sys.argv[5]); rnd = random.Random(SEED); md = ["## T430: does the junction act on pen strokes?\n"]
    data = {}
    for v, f in FILES.items():
        P = [p for p in T.pairs(T.lines(repo / "voynich_20261028/data" / f)) if p[0] == "space" and p[3] in EI and p[4] in SI]
        data[v] = (P, tables(P, rnd))
    md += ["### Controls (synthetic pairs, ZL size and strength)\n", "| Partition | Kind | Runs with p < .005 | Median S | Pass |", "|---|---|---:|---:|---|"]
    ok = True; target = excess(data["ZL"][1], list(range(len(ENDS))), list(range(len(STARTS))), len(ENDS), len(STARTS))
    for name, part in PARTS.items():
        for kind in ("class-led", "identity-led"):
            rs = [score(tables(synth(data["ZL"][0], part, kind, target, rnd), rnd, False), part, rnd) for _ in range(NCTL)]
            hits = sum(r["p"] < .005 for r in rs); good = hits >= 9 if kind == "class-led" else hits <= 1; ok &= good
            md.append(f"| {name} | {kind} | {hits}/{NCTL} | {statistics.median(r['S'] for r in rs):.2f} | {'yes' if good else 'no'} |")
            print(name, kind, hits, file=sys.stderr, flush=True)
    md.append(f"\nControls {'passed' if ok else 'FAILED'}.\n")
    md += ["### Voynich\n", "| Partition | Transcription | Pairs | Glyph excess MI (nats) | S (class share) | Random median | Random 99.5th | p |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    res = collections.defaultdict(dict)
    for name, part in PARTS.items():
        for v, (P, tabs) in data.items():
            r = score(tabs, part, rnd); res[name][v] = r
            md.append(f"| {name} | {v} | {len(P):,} | {r['full']:.4f} | {r['S']:.3f} | {r['med']:.3f} | {r['q995']:.3f} | {r['p']:.4f} |")
    md.append("")
    for name in PARTS:
        rv = res[name].values()
        verdict = ("control-failed" if not ok else "class-led" if all(r["p"] < .005 for r in rv) else
                   "refuted" if all(r["S"] <= r["med"] for r in rv) else "undecided")
        md.append(f"- {name}: Verdict: {verdict}")
    md += ["\n### Exploratory: best 3 classes by greedy merging (ZL)\n", f"- ends: {' | '.join(greedy(data['ZL'][1], 'end'))}", f"- starts: {' | '.join(greedy(data['ZL'][1], 'start'))}\n"]
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text("\n".join(md)); print("\n".join(md))
