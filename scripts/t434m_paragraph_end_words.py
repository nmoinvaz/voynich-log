"""T434m: how does the scribe keep a paragraph's last line from running short: longer spellings, filler, or neither?

Scribe's process. T434l: Voynich paragraphs almost never end on a line of 1-3 words (0 / 13 / 23 of 398 in ZL against
41 / 33 / 37 in a pour), and the line above a short last line is not squeezed. Three ways to get there. (a) Stretch: on
the last lines he picks longer spellings, so fewer words fit above and more are carried to the last line. (b) Padding: he
adds short filler words to a short last line (the zodiac scribe adds `ar`, `am`, `al`, `dy` in wide spots, T435).
(c) Neither: the paragraph's text itself ends where a few words stand on the last line, with no trace in the spellings.

Statistic. Paragraphs as in T434l (P0, start to end mark, all lines clean and gap-free), at least 4 lines. Inner words =
all but a line's first and last word. D = mean inner-word length in the paragraph's last two lines minus that in its
middle lines (neither first nor last two), per paragraph, averaged; 95% CI from 1,000 page bootstraps. Stretch gives D > 0,
padding D < 0, neither D near 0.

Pours (T434l's: each paragraph keeps its word count and line widths; own words shuffled, Naibbe, Timm; greedy and fit).
Plants on the own-word greedy pour, only in paragraphs whose poured last line holds 1-3 words. Stretch: the last two
lines' inner words are respelled to the longest of 20 same-first-letter spellings and the two lines are re-broken
greedily at the second-to-last line's width. Padding: short words drawn from {ar, al, am, dy, or, ol} (by the stream's
own counts) are inserted before the last line's final word until it holds 4 words.

Controls (run first). Stretch plant D CI lower > the highest pour D; padding plant D CI upper < the lowest pour D.

Decision rule (fixed before any Voynich number), in both ZL and IT2a: (a) stretch if D CI lower > the highest pour D;
(b) padding if D CI upper < the lowest pour D; (c) neither if D CI lies inside (padding plant D / 2, stretch plant D / 2);
otherwise undecided.

Usage: t434m_paragraph_end_words.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434l_widows as W  # noqa: E402

NBOOT, SEED = 1000, 4353
FILL = ("ar", "al", "am", "dy", "or", "ol")


def inner(ls): return [len(w) for l in ls for w in l[1:-1]]


def dstat(ps, rnd):
    by = collections.defaultdict(list)
    for pg, ls in ps:
        if len(ls) < 4: continue
        a, b = inner(ls[-2:]), inner(ls[1:-2])
        if a and b: by[pg].append(statistics.mean(a) - statistics.mean(b))
    pages = sorted(by)
    def d(pp):
        xs = [x for p in pp for x in by[p]]; return statistics.mean(xs)
    bs = sorted(d([pages[rnd.randrange(len(pages))] for _ in pages]) for _ in range(NBOOT))
    return dict(n=sum(len(v) for v in by.values()), D=d(pages), lo=bs[25], hi=bs[974])


def plant(ps, stream, rnd, kind, k=20):
    freq = collections.Counter(stream); by = collections.defaultdict(list)
    for w, c in freq.items(): by[w[0]].append((w, c))
    fw = [freq[f] + 1 for f in FILL]; out = []
    for pg, ls in ps:
        ls = [list(l) for l in ls]
        if len(ls) >= 4 and len(ls[-1]) <= 3:
            if kind == "pad":
                while len(ls[-1]) < 4: ls[-1].insert(len(ls[-1]) - 1 if len(ls[-1]) > 1 else 1, rnd.choices(FILL, fw)[0])
            else:
                Wp = T.width(ls[-2]); words = ls[-2] + ls[-1]
                for j in range(len(words)):
                    if 0 < j < len(words) - 1 and j != len(ls[-2]) - 1 and j != len(ls[-2]):
                        pool = by[words[j][0]]; words[j] = max(rnd.choices([x for x, _ in pool], [c for _, c in pool], k=k) + [words[j]], key=len)
                a, ln = [], -1
                while words and (not a or ln + 1 + len(words[0]) <= Wp): ln += 1 + len(words[0]); a.append(words.pop(0))
                ls[-2:] = [a, words] if words else [a]
        out.append((pg, ls))
    return out


def fmt(r): return f"| {r['n']} | {r['D']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}) |"


HDR = ["| Text | Paragraphs | D, last two lines minus middle lines (95% CI) |", "|---|---:|---|"]

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T434m: how does the scribe keep a paragraph's last line from running short?\n",
          "D = mean inner-word length (all but a line's first and last word) in the paragraph's last two lines minus that in its middle lines. "
          "Stretch gives D > 0, padding D < 0. 95% CIs from 1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); ps = W.paras(L); rnd = random.Random(SEED); mv = statistics.mean(len(w) for l in L for w in l["words"])
        own = [w for l in L if l["clean"] and l["ltype"] == "P0" for w in l["words"]]; random.Random(SEED).shuffle(own)
        streams = {"own words": own, "Naibbe": T.naibbe_words(repo), "Timm": T.timm_words(repo)}
        md += [f"### {v}\n"] + HDR; pd = []
        for name, st in streams.items():
            for mode in ("greedy", "fit"):
                r = dstat(W.pour(ps, st, random.Random(SEED + len(name)), mode, False, mv), rnd); pd.append(r["D"]); md.append(f"| {name} poured, {mode} " + fmt(r))
        base = W.pour(ps, own, random.Random(SEED + len("own words")), "greedy", False, mv)
        st_r = dstat(plant(base, own, random.Random(SEED), "stretch"), rnd); pa_r = dstat(plant(base, own, random.Random(SEED), "pad"), rnd)
        md += ["| Stretch plant " + fmt(st_r), "| Padding plant " + fmt(pa_r)]
        ok = st_r["lo"] > max(pd) and pa_r["hi"] < min(pd); res[(v, "ctrl")] = ok
        res[(v, "b")] = (max(pd), min(pd), st_r["D"], pa_r["D"])
        md.append(f"\nControls ({v}): {'pass' if ok else 'FAIL'}. Pour D {min(pd):+.3f} to {max(pd):+.3f}; stretch {st_r['D']:+.3f}, padding {pa_r['D']:+.3f}.\n")
        if phase == "controls" or not ok: continue
        r = dstat(ps, rnd); res[(v, "V")] = r; md += HDR + [f"| Voynich {v} " + fmt(r)]
        for lay in ("A", "B"):
            sub = [(pg, ls) for pg, ls in ps if next(l["lang"] for l in L if l["page"] == pg) == lay]; md.append(f"| Voynich {v}, {lay} " + fmt(dstat(sub, rnd)))
        md.append("")
    if phase != "controls":
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            V = {v: res[(v, "V")] for v in ("ZL", "IT2a")}; Bd = {v: res[(v, "b")] for v in ("ZL", "IT2a")}
            if all(V[v]["lo"] > Bd[v][0] for v in V): verdict = "(a) stretch: longer spellings on the last lines"
            elif all(V[v]["hi"] < Bd[v][1] for v in V): verdict = "(b) padding: short filler on the last line"
            elif all(Bd[v][3] / 2 < V[v]["lo"] and V[v]["hi"] < Bd[v][2] / 2 for v in V): verdict = "(c) neither: no trace in the spellings"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434m_controls.md" if phase == "controls" else "t434m.md")).write_text("\n".join(md)); print("\n".join(md))
