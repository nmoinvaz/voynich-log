"""T383d2, exploratory (decided after T383a found the plume tied to the next word's first glyph, and T383d's controls failed).
A suspension sign stands for an unwritten ending. The junction (previous word's last glyph sets the next word's first glyph) would then
follow the unwritten ending: after a marked word, the next word would start as it does after words ending in that ending.
1. Robustness: T383a's next context on body-line inner words only (no first lines, no line ends).
2. Fingerprint: per mixed frame, the next-word first-glyph distribution after marked minus after unmarked tokens, pooled (delta).
   For each candidate ending g: D_g = J[g] - J_frames, where J[g] is the next-first-glyph distribution after words ending in g and
   J_frames that after the frames' written endings. r_g = corr(delta, D_g); z against permuting marks within (frame, page).
Controls: Latin Bible poured into the Voynich lines. Positive: final m after a vowel dropped and the vowel marked, rate .7 (the
fingerprint should point to m). Negative: vowels marked at random, rate .3.
Usage: t383_fingerprint.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [NPERM]"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
import t383_context as tc  # noqa: E402
from t383_abbrev import plant_latin  # noqa: E402

NPERM, NG = 1000, 12
LATIN_V = {**{v: (v, 0) for v in "aeiou"}, **{v.upper(): (v, 1) for v in "aeiou"}}


def junction(L):
    J = collections.defaultdict(collections.Counter)
    for lg, pg, ws, gaps, st, en in L:
        for j in range(1, len(ws)):
            if not gaps[j]: J[ws[j - 1][-1]][ws[j][0]] += 1
    return J


def delta(T, marks, G):
    """Pooled within-frame difference of next-first-glyph shares, marked minus unmarked; weights = harmonic mean of the two counts."""
    by = collections.defaultdict(lambda: [collections.Counter(), collections.Counter()])
    for t, m in zip(T, marks):
        nx = t["ctx"].get("next")
        if nx is not None: by[t["frame"]][m][nx if nx in G else "other"] += 1
    d = collections.Counter(); W = 0.; wf = {}
    for f, (c0, c1) in by.items():
        n0, n1 = sum(c0.values()), sum(c1.values())
        if not n0 or not n1: continue
        w = 2 * n0 * n1 / (n0 + n1); W += w; wf[f] = w
        for g in G + ["other"]: d[g] += w * (c1[g] / n1 - c0[g] / n0)
    return [d[g] / W for g in G + ["other"]] if W else None, wf


def corr(x, y):
    mx, my = statistics.mean(x), statistics.mean(y); sx = sum((a - mx) ** 2 for a in x) ** .5; sy = sum((b - my) ** 2 for b in y) ** .5
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy or 1e-9)


def fingerprint(L, cmap, r, nperm):
    T = tc.tokens(L, cmap); marks = [t["mark"] for t in T]; J = junction(L)
    firsts = collections.Counter(w[0] for l in L for w in l[2]); G = [g for g, _ in firsts.most_common(NG)]
    ends = collections.Counter(w[-1] for l in L for w in l[2]); E = [g for g, n in ends.most_common(NG) if sum(J[g].values()) >= 200]
    prof = lambda g: [J[g][x] / sum(J[g].values()) for x in G] + [1 - sum(J[g][x] for x in G) / sum(J[g].values())]
    d, wf = delta(T, marks, G)
    if d is None: return None
    W = sum(wf.values()); base = [sum(wf[f] * prof(f[0][-1])[k] for f in wf if sum(J[f[0][-1]].values())) / W for k in range(len(G) + 1)]
    D = {g: [a - b for a, b in zip(prof(g), base)] for g in E}
    obs = {g: corr(d, D[g]) for g in E}; null = {g: [] for g in E}; S = tc.strata(T)
    for _ in range(nperm):
        pm = marks[:]
        for idx in S:
            v = [pm[x] for x in idx]; r.shuffle(v)
            for x, y in zip(idx, v): pm[x] = y
        dn, _ = delta(T, pm, G)
        for g in E: null[g].append(corr(dn, D[g]))
    z = {g: (obs[g] - statistics.mean(null[g])) / (statistics.pstdev(null[g]) or 1e-9) for g in E}
    return dict(r=obs, z=z, delta=dict(zip(G + ["other"], d)), frames=len(wf))


def body_next(L, cmap, r, nperm):
    T = [t for t in tc.tokens(L, cmap) if t["ctx"].get("pos") == "inner"]
    for t in T: t["prior"] = None
    return tc.measure(T, r, nperm)["vars"]["next"]


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6])
    nperm = int(sys.argv[7]) if len(sys.argv) > 7 else NPERM; r = random.Random(3836); L = lines(repo / src)
    B = pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w])
    md = [f"## T383d2, exploratory: junction fingerprint of the marks ({src})\n",
          "### 1. next on body-line inner words only (T383a statistic, 300 permutations within (frame, page))\n",
          "| Class | Slots with next | z next | O/E sh before q |", "|---|---:|---:|---:|"]
    for cls in ("plume", "loop"):
        v = body_next(L, tc.CLASSES[cls], r, 300)
        md.append(f"| {cls} | {v['n']} | {v['z']:.1f} | {v['vals'].get('q', {}).get('oe', float('nan')):.2f} |")
    md += ["", f"### 2. Fingerprint: corr(delta, J[g] - J[written ending]) per candidate ending g, z against {nperm} permutations\n",
           "| Text | Class | Frames | Best g (r, z) | All g: r (z) |", "|---|---|---:|---|---|"]
    runs = [("Latin, final m suspended", plant_latin(B, r, "abbrev"), LATIN_V), ("Latin, vowels marked at random", plant_latin(B, r, "random"), LATIN_V),
            ("Voynich A+B", L, tc.CLASSES["plume"]), ("Voynich A+B", L, tc.CLASSES["loop"])]
    for name, LL, cm in runs:
        f = fingerprint(LL, cm, r, nperm)
        cls = "vowel" if cm is LATIN_V else ("plume" if cm is tc.CLASSES["plume"] else "loop")
        if f is None: md.append(f"| {name} | {cls} | 0 | - | - |"); continue
        b = max(f["z"], key=f["z"].get)
        md.append(f"| {name} | {cls} | {f['frames']} | `{b}` ({f['r'][b]:+.2f}, {f['z'][b]:.1f}) | " +
                  " ".join(f"`{g}` {f['r'][g]:+.2f} ({f['z'][g]:.1f})" for g in sorted(f["z"], key=lambda g: -f["z"][g])) + " |")
        if name.startswith("Voynich"): md.append(f"| (delta: next-first shares, marked minus unmarked) | {cls} | | | " + " ".join(f"`{g}` {v:+.3f}" for g, v in f["delta"].items()) + " |")
    md += ["", "- Rule (exploratory, set before this run): suspension-like if the best ending's z >= 5 with r > 0 in both transcriptions, "
           "and the Latin suspension control points to `m` at z >= 5 while the random control stays under 5.\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
