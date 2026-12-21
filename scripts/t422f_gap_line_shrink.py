"""T422f: do B lines broken by a drawing also shrink their last word (T418c2's lead, which used only lines without gaps)?
Scribe's process: T418c2 (exploratory) found that in B the last word of a line whose text goes on is shorter than its line-mates
(+.37 ZL / +.53 IT2a glyph units), while paragraph-final lines end on a longer word: a scribe fitting the margin, or a form used where
the text continues. Lines broken by a plant stem were left out, so they are held out. A scribe fitting words to an edge also shortens
the word he writes just before the stem.
Falsifier: in B gap lines whose text goes on, the last word at the margin is no shorter than the line's middle words.
Lines: non-final, non-first paragraph lines with a drawing gap (T418c's parser; T418c2's group N), last word readable. Middle words:
readable words that are not the line's first or last and do not touch a gap. s_m = mean middle length minus the last word's length;
s_s = mean middle length minus the length of the last word ahead of a gap (when that word is not the line's first); descriptive
s_p for the first word after a gap. Glyph units as T418c. Mean over lines, 95% CI with pages resampled (2000 draws).
Controls (each transcription, B, 10 runs): the Voynich's words shuffled across the readable slots of their page (T418c2's shuffle):
negative, CI includes 0 for s_m and s_s in at least 9 of 10; plant at the lead's size: with probability .2 the last word, and the
last word ahead of a gap, is swapped for a word of the page two glyph units shorter (adds about .4); CI above 0 in at least 8 of 10
for each measure.
Rule, fixed before running, B, ZL and IT2a: control-failed if a control misses its bar. Margin: supported (the shrink holds on held-out
lines) if s_m's CI is above 0 in both transcriptions; refuted if its upper end is below .2 in both; else undecided. Stem: the same bars
for s_s. A is descriptive (A showed no shrink in T418c2).
Usage: t422f_gap_line_shrink.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t418c_short_line_end import full_lines  # noqa: E402

NBOOT, NRUN, SEED, P = 2000, 10, 4226, .2


def eligible(L, lg):
    """(page, toks) for non-final, non-first paragraph lines with a gap and a readable last word."""
    return [(l["page"], l["toks"]) for l in L if l["lg"] == lg and l["gap"] and not l["plast"] and not l["pfirst"] and l["toks"][-1][1] is not None]


def measures(toks):
    n = len(toks); gap_after = [j + 1 < n and toks[j + 1][0] == "gap" for j in range(n)]
    mid = [w for j, (s, w) in enumerate(toks) if 0 < j < n - 1 and w is not None and s != "gap" and not gap_after[j]]
    if not mid: return None
    m = statistics.mean(len(w) for w in mid); out = {"m": m - len(toks[-1][1])}
    st = [j for j in range(1, n - 1) if gap_after[j] and toks[j][1] is not None]
    if st: out["s"] = statistics.mean(m - len(toks[j][1]) for j in st)
    po = [j for j in range(1, n) if toks[j][0] == "gap" and toks[j][1] is not None and j < n - 1]
    if po: out["p"] = statistics.mean(m - len(toks[j][1]) for j in po)
    return out


def summary(E, r):
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for pg, toks in E:
        x = measures(toks)
        if x:
            for k, v in x.items(): by[k][pg].append(v)
    out = {}
    for k in ("m", "s", "p"):
        pages = sorted(by[k]); v = [x for p in pages for x in by[k][p]]
        if not v: out[k] = (0, float("nan"), (float("nan"), float("nan"))); continue
        b = sorted(statistics.mean([x for p in (r.choice(pages) for _ in pages) for x in by[k][p]]) for _ in range(NBOOT))
        out[k] = (len(v), statistics.mean(v), (b[int(.025 * NBOOT)], b[int(.975 * NBOOT) - 1]))
    return out


def shuffle(E, r):
    pool = collections.defaultdict(list)
    for pg, toks in E: pool[pg] += [w for _, w in toks if w is not None]
    for v in pool.values(): r.shuffle(v)
    it = {p: iter(v) for p, v in pool.items()}
    return [(pg, [(s, next(it[pg]) if w is not None else None) for s, w in toks]) for pg, toks in E], pool


def plant(E, pool, r):
    bylen = {p: collections.defaultdict(list) for p in pool}
    for p, v in pool.items():
        for w in v: bylen[p][len(w)].append(w)
    out = []
    for pg, toks in E:
        toks = list(toks); n = len(toks)
        for j in range(1, n):
            s, w = toks[j]
            if w is None or not (j == n - 1 or (j + 1 < n and toks[j + 1][0] == "gap")): continue
            if r.random() < P and bylen[pg].get(len(w) - 2): toks[j] = (s, r.choice(bylen[pg][len(w) - 2]))
        out.append((pg, toks))
    return out


def cell(x): return f"{x[1]:+.2f} ({x[2][0]:+.2f} to {x[2][1]:+.2f}), {x[0]}"


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    T = {n: full_lines(repo / f"voynich_20261028/data/{f}.txt") for n, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n"))}
    hdr = ["| Text | s_m: last word at the margin | s_s: last word ahead of a gap | s_p: first word after a gap |", "|---|---|---|---|"]
    md = ["## T422f: do B lines broken by a drawing shrink their last word?\n",
          "Non-final, non-first paragraph lines with a drawing gap (held out from T418c2). s = mean length of middle words (not first, last, "
          "or touching a gap) minus the word's length, glyph units; positive = shorter. Cells: mean (95% CI, pages resampled), lines.\n",
          "### Controls (B, words shuffled within page)\n", "| Transcription | Negative: CI includes 0 (s_m / s_s) | Plant at the lead's size: CI above 0 (s_m / s_s) | Plant mean s_m / s_s |",
          "|---|---|---|---|"]
    ctl = True
    for name in ("ZL", "IT2a"):
        E = eligible(T[name], "B"); neg = collections.Counter(); pos = collections.Counter(); pm = collections.defaultdict(list)
        for k in range(NRUN):
            rr = random.Random(SEED + 13 * k); X, pool = shuffle(E, rr); G = summary(X, rr)
            for m in "ms": neg[m] += G[m][2][0] <= 0 <= G[m][2][1]
            G = summary(plant(X, pool, rr), rr)
            for m in "ms": pos[m] += G[m][2][0] > 0; pm[m].append(G[m][1])
            print(name, k, file=sys.stderr, flush=True)
        ok = all(neg[m] >= 9 and pos[m] >= 8 for m in "ms"); ctl &= ok
        md.append(f"| {name} | {neg['m']}/10 / {neg['s']}/10 | {pos['m']}/10 / {pos['s']}/10 | {statistics.mean(pm['m']):+.2f} / {statistics.mean(pm['s']):+.2f} |")
    md += ["", f"Controls: {'pass' if ctl else 'FAIL'} (negative includes 0 in 9+ of 10, plant above 0 in 8+ of 10, both measures, both transcriptions).\n",
           "### Voynich\n"] + hdr
    res = {}
    for name in ("ZL", "IT2a"):
        for lg in "BA":
            G = summary(eligible(T[name], lg), r); res[(name, lg)] = G
            md.append(f"| Voynich {name} {lg}{'' if lg == 'B' else ' (descriptive)'} | {cell(G['m'])} | {cell(G['s'])} | {cell(G['p'])} |")
    read = lambda m: ("supported" if all(res[(n, "B")][m][2][0] > 0 for n in ("ZL", "IT2a")) else
                      "refuted" if all(res[(n, "B")][m][2][1] < .2 for n in ("ZL", "IT2a")) else "undecided")
    v = {m: "control-failed" if not ctl else read(m) for m in "ms"}
    md += ["", f"- B margin (s_m): {v['m']}; B stem (s_s): {v['s']}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
