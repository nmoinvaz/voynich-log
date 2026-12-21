"""T434k: do narrow lines hold shorter words?

Scribe's process. Lines on one page differ in width where a drawing takes room. (a) A scribe filling running text into
whatever width he has writes the words as they come; a narrow line just holds fewer of them, and the words inside the
line are as long as anywhere. (b) A scribe who sets a fixed amount of text per line (one unit, verse-like; the junction
resets at every line break, which prose wrapped to the same widths does not do, T110 and T116) or who picks spellings with the line's width in mind writes shorter spellings
in narrow lines. Then word length inside the line follows the width.

Statistic. Lines: P0, clean, no drawing gap, neither the first nor the last line of a paragraph, at least 4 words. Inner
words = all but the first and last (edge forms and the last word's fit stay out). Within-page OLS of the inner words' mean
length on the line's width; the slope is turned into an elasticity e = slope x mean width / mean inner length. 95% CI from
1,000 page-cluster bootstraps.

Falsifier for (b): e no higher than running text poured into the same widths. Competing mechanisms: the last word's fit
and the break rule (end effects reach the inner words through the word count); the pours carry them. Drawings and page
position could change vocabulary as well as width; the regression is within page, and T413c found no top-to-bottom
drift.

Controls (run first). Pours into the Voynich's own lines (T434b2's pour, u = 1), streams: the transcription's own words
shuffled, Naibbe, Timm; rules greedy, threshold, fit K=5. B0 = the highest pour e. Positive (version 2): a per-line plant on the own-word
greedy pour. With probability .5 per line, the line is rewritten with a fixed number of words (the page's median count),
each respelled to the one of 20 same-first-letter spellings (drawn by frequency) closest to (the Voynich line's width -
spaces) / that count. The half plant must give e CI lower > B0; its point value is B_half. Version 1 respelled toward the
line's own mean word length, which adds no tie to width, and failed (t434k_controls_v1.md).

Decision rule (fixed before any Voynich number). Supported (narrow lines get shorter words) if the Voynich's e CI lower >
B0 in both ZL and IT2a. Refuted (word length inside lines ignores the width) if e CI upper < (B0 + B_half) / 2 in both.
Otherwise undecided. Specificity: Timm's own lines have one width (55), so only the pours speak for the generators.

Usage: t434k_narrow_lines.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434a_lookahead as A  # noqa: E402
import t434b2_fill_checks as B2  # noqa: E402

NBOOT, SEED = 1000, 4351


def lines_set(L):
    return [i for i, l in enumerate(L) if l["clean"] and not l["gap"] and l["ltype"] == "P0" and not l["pstart"] and not l["pend"]]


def rows(words, pages, idx):
    out = []
    for i in idx:
        ws = words[i]
        if len(ws) < 4: continue
        out.append((pages[i], statistics.mean(len(w) for w in ws[1:-1]), T.width(ws)))
    return out


def estat(rs, rnd):
    by = collections.defaultdict(list)
    for p, y, x in rs: by[p].append((y, x))
    pages = [p for p in by if len(by[p]) >= 2]
    sums = {}
    for p in pages:
        ys, xs = zip(*by[p]); my, mx = statistics.mean(ys), statistics.mean(xs)
        sums[p] = (sum((x - mx) * (y - my) for y, x in by[p]), sum((x - mx) ** 2 for _, x in by[p]))
    my_all = statistics.mean(y for _, y, _ in rs); mx_all = statistics.mean(x for _, _, x in rs)
    def e(ps):
        sxy = sum(sums[p][0] for p in ps); sxx = sum(sums[p][1] for p in ps)
        return sxy / sxx * mx_all / my_all if sxx else float("nan")
    bs = sorted(e([pages[rnd.randrange(len(pages))] for _ in pages]) for _ in range(NBOOT))
    return dict(n=sum(len(by[p]) for p in pages), pages=len(pages), e=e(pages), lo=bs[25], hi=bs[974])


def plant(L, words, idx, stream, rate, rnd, k=20):
    """Version 2: with the given rate per line, the line is rewritten with the page's median word count of stream words, each
    respelled to the same-first-letter spelling (of 20 drawn by frequency, or itself) closest to (width - spaces) / count,
    width being the Voynich line's own width scaled to the stream."""
    freq = collections.Counter(stream); by = collections.defaultdict(list)
    for w, c in freq.items(): by[w[0]].append((w, c))
    mv = statistics.mean(len(w) for l in L for w in l["words"]); ms = statistics.mean(len(w) for w in stream[:20000]); f = (ms + 1) / (mv + 1)
    cnt = collections.defaultdict(list)
    for i in idx: cnt[L[i]["page"]].append(len(L[i]["words"]))
    med = {p: max(4, round(statistics.median(c))) for p, c in cnt.items()}
    out = [list(ws) for ws in words]; j = 0
    for i in idx:
        if rnd.random() >= rate: continue
        n = med[L[i]["page"]]; tgt = (T.width(L[i]["words"]) * f - (n - 1)) / n; new = []
        for _ in range(n):
            w = stream[j % len(stream)]; j += 1; pool = by[w[0]]
            cand = rnd.choices([x for x, _ in pool], [c for _, c in pool], k=k) + [w]
            new.append(min(cand, key=lambda x: (abs(len(x) - tgt), x)))
        out[i] = new
    return out


def fmt(r): return f"| {r['pages']} | {r['n']} | {r['e']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}) |"


HDR = ["| Text | Pages | Lines | e (95% CI) |", "|---|---:|---:|---|"]

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T434k: do narrow lines hold shorter words?\n",
          "e = elasticity of the inner words' mean length (all but first and last) with the line's width, within page. 95% CIs from 1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); idx = lines_set(L); pages = [l["page"] for l in L]; rnd = random.Random(SEED)
        own = [w for l in L if l["clean"] and l["ltype"] == "P0" for w in l["words"]]; random.Random(SEED).shuffle(own)
        streams = {"own words": own, "Naibbe": T.naibbe_words(repo), "Timm": T.timm_words(repo)}
        md += [f"### {v}\n"] + HDR; es = []
        for name, st in streams.items():
            for mode in ("greedy", "threshold", "fit"):
                pw = B2.pour(L, st, random.Random(SEED + len(name)), mode, 1.0, 5); r = estat(rows(pw, pages, idx), rnd); es.append(r["e"])
                md.append(f"| {name} poured, {mode} " + fmt(r))
        B0 = max(es)
        base = B2.pour(L, own, random.Random(SEED + len("own words")), "greedy", 1.0, 5)
        half = estat(rows(plant(L, base, idx, own, .5, random.Random(SEED)), pages, idx), rnd)
        full = estat(rows(plant(L, base, idx, own, 1.0, random.Random(SEED)), pages, idx), rnd)
        md += [f"| Plant on own-word greedy pour, half the lines " + fmt(half), f"| Plant on own-word greedy pour, every line " + fmt(full)]
        ok = half["lo"] > B0; res[(v, "ctrl")] = ok; res[(v, "B0")] = B0; res[(v, "Bh")] = half["e"]
        md.append(f"\nControls ({v}): half plant CI lower {half['lo']:+.3f} vs B0 {B0:+.3f}: {'pass' if ok else 'FAIL'}. Refute bar (B0 + B_half) / 2 = {(B0 + half['e']) / 2:+.3f}.\n")
        if phase == "controls" or not ok: continue
        r = estat(rows([l["words"] for l in L], pages, idx), rnd); res[(v, "V")] = r
        md += HDR + [f"| Voynich {v} " + fmt(r)]
        for lay in ("A", "B"):
            md.append(f"| Voynich {v}, {lay} " + fmt(estat(rows([l["words"] for l in L], pages, [i for i in idx if L[i]["lang"] == lay]), rnd)))
        md.append("")
    if phase != "controls":
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            if all(res[(v, "V")]["lo"] > res[(v, "B0")] for v in ("ZL", "IT2a")): verdict = "supported: narrow lines get shorter words"
            elif all(res[(v, "V")]["hi"] < (res[(v, "B0")] + res[(v, "Bh")]) / 2 for v in ("ZL", "IT2a")): verdict = "refuted: word length inside lines ignores the width"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434k_controls.md" if phase == "controls" else "t434k.md")).write_text("\n".join(md)); print("\n".join(md))
