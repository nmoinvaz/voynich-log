"""T383e, exploratory (after T383a): where along the paragraph and the line does the scribe add the mark? Given the word, marked-slot
O/E by line number in the paragraph (1..5+), word number in the line (1..7+, and last), and paragraph number on the page (1..3+).
Expected counts and z come from permuting marks within (frame, page), as in T383a. Latin with u written V at random is the flat
reference.
Usage: t383_profile.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [NPERM]"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
import t383_context as tc  # noqa: E402


def places(L):
    """Per (line index, word index): labels for line-in-paragraph, word-in-line, paragraph-on-page."""
    out = {}; ln = 0; par = 0; prev_pg = None
    for i, (lg, pg, ws, gaps, st, en) in enumerate(L):
        if pg != prev_pg: par = 0; ln = 0; prev_pg = pg
        if st or ln == 0: ln = 1; par += 1
        else: ln += 1
        n = len(ws)
        for j in range(n):
            out[(i, j)] = dict(line=f"L{min(ln, 5)}", word="last" if j == n - 1 and n > 1 else f"W{min(j + 1, 7)}", para=f"P{min(par, 3)}")
        if en: ln = 0
    return out


def profile(L, cmap, r, nperm):
    T = tc.tokens(L, cmap); P = places(L)
    # recover (line, word) of each token from its reading order
    order = {}; k = 0
    for i, l in enumerate(L):
        for j in range(len(l[2])): order[k] = (i, j); k += 1
    lab = [P[order[t["order"]]] for t in T]; marks = [t["mark"] for t in T]; S = tc.strata(T)
    mixed = {t["frame"] for t in T if t["mark"]} & {t["frame"] for t in T if not t["mark"]}
    keep = [x for x, t in enumerate(T) if t["frame"] in mixed]
    def count(ms):
        c = collections.Counter()
        for x in keep:
            if ms[x]:
                for dim, v in lab[x].items(): c[(dim, v)] += 1
        return c
    obs = count(marks); null = collections.defaultdict(list); n = collections.Counter()
    for x in keep:
        for dim, v in lab[x].items(): n[(dim, v)] += 1
    for _ in range(nperm):
        pm = marks[:]
        for idx in S:
            v = [pm[x] for x in idx]; r.shuffle(v)
            for x, y in zip(idx, v): pm[x] = y
        c = count(pm)
        for key in n: null[key].append(c[key])
    return {key: (n[key], obs[key] / statistics.mean(null[key]) if statistics.mean(null[key]) else float("nan"),
                  (obs[key] - statistics.mean(null[key])) / (statistics.pstdev(null[key]) or 1e-9)) for key in n}


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6])
    nperm = int(sys.argv[7]) if len(sys.argv) > 7 else 300; r = random.Random(3837); L = lines(repo / src)
    B = pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w])
    Bl = [(lg, pg, [tuple("V" if (g == "u" and r.random() < .5) else g for g in w) for w in ws], gaps, st, en) for lg, pg, ws, gaps, st, en in B]
    runs = [("Latin u/V random", Bl, tc.LATIN["u"])] + [(f"Voynich A+B {c}", L, tc.CLASSES[c]) for c in ("plume", "loop", "bench")] + \
           [(f"Voynich {lg} {c}", [l for l in L if l[0] == lg], tc.CLASSES[c]) for lg in ("A", "B") for c in ("plume", "loop")]
    order = {"line": [f"L{i}" for i in range(1, 6)], "word": [f"W{i}" for i in range(1, 8)] + ["last"], "para": ["P1", "P2", "P3"]}
    md = [f"## T383e, exploratory: where along the paragraph and line the mark is added ({src})\n",
          f"Marked-slot O/E given the frame (z), mixed frames, {nperm} permutations within (frame, page). L = line of the paragraph (5 = 5+), "
          "W = word of the line (7 = 7+; last word separate), P = paragraph of the page (3 = 3+).\n"]
    prof = {name: profile(LL, cm, r, nperm) for name, LL, cm in runs}
    for dim, cols in order.items():
        md += [f"### By {dim}\n", "| Text | " + " | ".join(cols) + " |", "|---|" + "---:|" * len(cols)]
        for name, p in prof.items():
            md.append(f"| {name} | " + " | ".join(f"{p[(dim, c)][1]:.2f} ({p[(dim, c)][2]:+.1f})" if (dim, c) in p else "-" for c in cols) + " |")
        md.append("")
    outp.write_text("\n".join(md)); print("\n".join(md))
