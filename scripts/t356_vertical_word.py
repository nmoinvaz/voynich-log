"""T356: is a word avoided straight below the same word? Same whole word, lower word vs the upper word covering its start offset (no-gap
lines of one paragraph, lower word not first). The null permutes lower words within (page, fifth of the line).
  above     the line directly above
  two_up    the line two above, same paragraph
  other     a random other no-gap line of the same page, not adjacent (no writing contact)
  latin, german   Bible words poured into the Voynich's own lines (same pages, word counts, gaps), line directly above
Usage: t356_vertical_word.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t348_vertical_avoid import cover, offsets  # noqa: E402
from t355_vertical_repeat import oe  # noqa: E402

SEED = 356


def word_pairs(up, lo, d=0):
    oa, _ = offsets(up[2]); ob, nb = offsets(lo[2]); out = []
    for k in range(1, len(lo[2])):
        c = cover(up[2], oa, ob[k]) + d
        if 0 <= c < len(up[2]): out.append(((lo[1], min(4, 5 * ob[k] // max(nb, 1))), up[2][c], lo[2][k]))
    return out


def ok(l): return not any(l[3])


def collect(L, r):
    out = collections.defaultdict(list); bypage = collections.defaultdict(list)
    for i, l in enumerate(L):
        if ok(l): bypage[l[1]].append(i)
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[1] != b[1] or b[4] or a[5] or not ok(a) or not ok(b): continue
        out["above"] += word_pairs(a, b); out["above_d1"] += word_pairs(a, b, 1)
        if i >= 2 and L[i - 2][1] == b[1] and not a[4] and not L[i - 2][5] and ok(L[i - 2]): out["two_up"] += word_pairs(L[i - 2], b)
        far = [j for j in bypage[b[1]] if abs(j - i) > 2]
        if far: out["other"] += word_pairs(L[r.choice(far)], b)
    return out


def pour(L, words):
    it = iter(words); out = []
    for lg, pg, ws, gaps, st, en in L: out.append((lg, pg, [tuple(next(it)) for _ in ws], gaps, st, en))
    return out


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6]); r = random.Random(SEED)
    L = lines(repo / src); pages = sorted({l[1] for l in L}); r.shuffle(pages); half = {p: i % 2 for i, p in enumerate(pages)}
    P = collect(L, r); rows = {}
    for lang in ("Latin", "German"):
        ws = [w for w in (clean(x) for x in bible_u(bib, lang)) if w]; P[lang.lower()] = collect(pour(L, ws), r)["above"]
    word = lambda w: tuple(w)
    names = dict(above="Line above", above_d1="Line above, one word right", two_up="Two lines above", other="Other line of the page, not adjacent",
                 latin="Latin Bible in the Voynich's lines, line above", german="German Bible in the Voynich's lines, line above")
    for k in names:
        rows[k] = oe(P[k], r, word); rows[(k, 0)] = oe([p for p in P[k] if half[p[0][0]] == 0], r, word); rows[(k, 1)] = oe([p for p in P[k] if half[p[0][0]] == 1], r, word)
    sup = all(rows[("above", h)][1] <= .75 and rows[("above", h)][2] <= -4 for h in (0, 1)) and all(rows[k][1] >= .85 for k in ("two_up", "other", "latin", "german"))
    ref = any(rows[k][1] <= .75 for k in ("other", "latin", "german"))
    verdict = ("supported: a word is avoided straight below the same word, and only where the lines touch" if sup else
               "refuted: the avoidance shows up without writing contact or in ordinary text, so it comes from the measure or the vocabulary" if ref else "undecided")
    md = [f"## T356: same word straight below itself ({src})\n",
          "Same whole word, lower word (not first in its line) vs the upper word covering its start; no-gap lines of one paragraph. Null: lower "
          "words permuted within (page, fifth of the line), 1000 permutations. Pages split at random into halves (seed 356).\n",
          "| Pairs | n | Same word O/E | z | Half 1: O/E, z | Half 2: O/E, z |", "|---|---:|---:|---:|---|---|"]
    for k, nm in names.items():
        n, o, z = rows[k]; a, b = rows[(k, 0)], rows[(k, 1)]
        md.append(f"| {nm} | {n} | {o:.2f} | {z:.1f} | {a[1]:.2f}, {a[2]:.1f} | {b[1]:.2f}, {b[2]:.1f} |")
    md += ["", "- Rule, fixed before the run: supported if the line above gives O/E <= 0.75 and z <= -4 in both halves while two lines above, "
           "a non-adjacent line and both Bible texts give O/E >= 0.85; refuted if a non-adjacent line or a Bible text gives O/E <= 0.75; else undecided.",
           f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
