"""T418c2 (exploratory, designed after T418c's Latin control failed and after its Voynich rows were seen): which line ends shrink?
Scribe's process, three habits, three patterns of the last word's shortening s (mean length of words 2 .. n-1 minus the last word's):
  fitting the margin: lines that reach the margin shrink (non-final lines N and full paragraph-final lines FF), lines that stop
  short (paragraph-final lines with fill <= .6, SF) do not;
  a line-end form: every line end shrinks (N, FF and SF);
  a continuation form: only lines whose text goes on to the next line shrink (N), paragraph ends do not (FF and SF).
Lines as T418c (no drawing gaps, last word readable, 3+ readable words, paragraphs of 2+ lines; N excludes paragraph-first lines;
FF = paragraph-final lines with fill >= .85). Mean s per group with 95% CIs (pages resampled, 2000 draws); s by word count descriptive.
Controls replace T418c's Latin pours, whose word lengths were too noisy: the Voynich's own words shuffled across the line slots of
their page and layout (negative: no group shrinks), then a plant on the shuffled text: with probability .3 the last word of a planted
line is swapped for a word of the same page two glyph units shorter (margin plant: N and FF; form plant: all; continuation plant: N).
A control run counts as recovered when every planted group's CI is above 0 and every unplanted group's CI includes 0; 10 runs each.
No verdict is scored: the result is exploratory either way.
Usage: t418c2_line_end_groups.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t418c_short_line_end import full_lines  # noqa: E402

NBOOT, NRUN, SEED, P = 2000, 10, 41832, .3
PLANTS = {"margin": {"N", "FF"}, "form": {"N", "FF", "SF"}, "continuation": {"N"}}


def group(l, med):
    fill = l["chars"] / med[l["page"]]
    if not l["plast"]: return None if l["pfirst"] else "N"
    if l["pfirst"]: return None
    return "SF" if fill <= .6 else "FF" if fill >= .85 else None


def eligible(L, lg):
    by = collections.defaultdict(list)
    for l in L:
        if l["lg"] == lg and not l["plast"]: by[l["page"]].append(l["chars"])
    med = {p: statistics.median(v) for p, v in by.items()}; out = []
    for l in L:
        if l["lg"] != lg or l["gap"] or l["page"] not in med: continue
        g = group(l, med); ws = [w for _, w in l["toks"]]
        if g and ws[-1] is not None and sum(w is not None for w in ws) >= 3 and any(w is not None for w in ws[1:-1]): out.append((g, l["page"], ws))
    return out


def s_of(ws):
    mid = [w for w in ws[1:-1] if w is not None]; return statistics.mean(len(w) for w in mid) - len(ws[-1])


def groups(E, r):
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for g, p, ws in E: by[g][p].append(s_of(ws))
    out = {}
    for g in ("N", "FF", "SF"):
        pages = sorted(by[g]); v = [x for p in pages for x in by[g][p]]
        if not v: out[g] = (0, float("nan"), (float("nan"), float("nan"))); continue
        b = sorted(statistics.mean([x for p in (r.choice(pages) for _ in pages) for x in by[g][p]]) for _ in range(NBOOT))
        out[g] = (len(v), statistics.mean(v), (b[int(.025 * NBOOT)], b[int(.975 * NBOOT) - 1]))
    return out


def shuffle(E, r):
    pool = collections.defaultdict(list)
    for g, p, ws in E: pool[p] += [w for w in ws if w is not None]
    for v in pool.values(): r.shuffle(v)
    it = {p: iter(v) for p, v in pool.items()}
    return [(g, p, [next(it[p]) if w is not None else None for w in ws]) for g, p, ws in E], pool


def plant(E, pool, kind, r):
    bylen = {p: collections.defaultdict(list) for p in pool}
    for p, v in pool.items():
        for w in v: bylen[p][len(w)].append(w)
    out = []
    for g, p, ws in E:
        last = ws[-1]
        if g in PLANTS[kind] and r.random() < P and bylen[p].get(len(last) - 2): ws = ws[:-1] + [r.choice(bylen[p][len(last) - 2])]
        out.append((g, p, ws))
    return out


def fmt(name, G): return f"| {name} | " + " | ".join(f"{G[g][1]:+.2f} ({G[g][2][0]:+.2f} to {G[g][2][1]:+.2f}), {G[g][0]}" for g in ("N", "FF", "SF")) + " |"


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    T = {n: full_lines(repo / f"voynich_20261028/data/{f}.txt") for n, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n"))}
    hdr = ["| Text | N: non-final lines | FF: full paragraph-final | SF: short paragraph-final |", "|---|---|---|---|"]
    md = ["## T418c2 (exploratory): which line ends shrink their last word?\n",
          "s = mean glyph-unit length of words 2 .. n-1 minus the last word's (positive = last word shorter). Cells: mean s (95% CI, pages "
          "resampled), lines.\n", "### Controls (Voynich words shuffled within page; plants on the shuffled text)\n"] + hdr
    rec = collections.Counter()
    for name in ("ZL", "IT2a"):
        for lg in "AB":
            E = eligible(T[name], lg)
            for kind in ("none", "margin", "form", "continuation"):
                for k in range(NRUN):
                    rr = random.Random(SEED + 10 * k); X, pool = shuffle(E, rr)
                    if kind != "none": X = plant(X, pool, kind, rr)
                    G = groups(X, r); want = PLANTS.get(kind, set())
                    ok = all((G[g][2][0] > 0) if g in want else (G[g][2][0] <= 0 <= G[g][2][1]) for g in ("N", "FF", "SF"))
                    rec[(name, lg, kind)] += ok
                    if k == 0: md.append(fmt(f"{name} {lg}, shuffled, {kind} plant, run 1", G))
    md += ["", "Runs recovering the planted pattern (of 10): " + ", ".join(f"{n} {lg} {k} {c}" for (n, lg, k), c in rec.items()), "",
           "### Voynich\n"] + hdr
    for name in ("ZL", "IT2a"):
        for lg in "AB":
            E = eligible(T[name], lg); md.append(fmt(f"Voynich {name} {lg}", groups(E, r)))
            for lo, hi in ((3, 5), (6, 8), (9, 99)):
                Es = [e for e in E if lo <= sum(w is not None for w in e[2]) <= hi]
                if Es: md.append(fmt(f"Voynich {name} {lg}, {lo}-{hi if hi < 99 else ''} words", groups(Es, r)))
            print("\n".join(md[-4:]), file=sys.stderr, flush=True)
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
