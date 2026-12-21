"""T434n: are B one-off words the filler that keeps a paragraph's last line from running short?

Scribe's process. T434l: paragraphs almost never end on a line of 1-3 words, and in B the lines above short last lines are
full, so no words were moved; the end adapts. T434m: not by longer spellings. One way left is to write extra words on a
short last line. STRUCTURE's open row on B one-off words (T340, T341: an insertion signature, written in while the line
was written) asks whether they are nulls written on the fly. If the scribe pads short last lines with made-up words,
one-off words gather on paragraphs' last lines.

Statistic. Paragraphs as in T434l (P0, start to end mark, all lines clean and gap-free), at least 3 lines. Inner words =
all but a line's first and last word. One-off = a word type seen once in the transcription's paragraph text. H = share of
one-offs among the inner words of the last line minus that among the inner words of the middle lines (neither first nor
last), pooled per page; 95% CI from 1,000 page bootstraps. Scored on B pages (where the signature was found and where the
lines above short last lines are full); A reported.

Pours (T434l's: each paragraph keeps its word count and widths; own words shuffled, Naibbe, Timm; greedy and fit).
One-offs in pours are counted in the poured text. Positive control: on the own-word greedy pour, paragraphs whose last line
holds 1-3 words get made-up words (3-6 glyphs drawn from the stream's glyph frequencies) inserted before its final word
until it holds 4 words.

Falsifier: H at the pours' level. Competing mechanism: content that brings rare words at a paragraph's end (a name, a
closing term); it would raise H too, so a positive H is read with T434m's padding lean, not alone.

Controls (run first): the plant's H CI lower > the highest pour H. Bar = (highest pour H + plant H) / 2.

Decision rule (fixed before any Voynich number), B pages, both ZL and IT2a: supported (one-offs gather on last lines) if
H CI lower > the highest pour H; refuted if H CI upper < Bar; otherwise undecided.

Usage: t434n_final_line_hapax.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434l_widows as W  # noqa: E402
import t434c_restart_after_stem as C  # noqa: E402

NBOOT, SEED = 1000, 4354


def hstat(ps, counts, rnd):
    by = collections.defaultdict(lambda: [0, 0, 0, 0])
    for pg, ls in ps:
        if len(ls) < 3: continue
        a = [w for w in ls[-1][1:-1]]; b = [w for l in ls[1:-1] for w in l[1:-1]]
        t = by[pg]; t[0] += sum(counts[w] == 1 for w in a); t[1] += len(a); t[2] += sum(counts[w] == 1 for w in b); t[3] += len(b)
    pages = [p for p in by if by[p][1] and by[p][3]]
    def h(pp):
        s = [sum(by[p][i] for p in pp) for i in range(4)]; return s[0] / s[1] - s[2] / s[3]
    bs = sorted(h([pages[rnd.randrange(len(pages))] for _ in pages]) for _ in range(NBOOT))
    s = [sum(by[p][i] for p in pages) for i in range(4)]
    return dict(n=len(pages), H=h(pages), lo=bs[25], hi=bs[974], last=s[0] / s[1], mid=s[2] / s[3], nlast=s[1])


def counts_of(ps): return collections.Counter(w for _, ls in ps for l in ls for w in l)


def plant(ps, stream, rnd):
    g = collections.Counter(x for w in stream[:50000] for x in C.G1.findall(w)); gl, gw = list(g), list(g.values()); out = []
    for pg, ls in ps:
        ls = [list(l) for l in ls]
        if len(ls) >= 3 and len(ls[-1]) <= 3:
            while len(ls[-1]) < 4: ls[-1].insert(max(1, len(ls[-1]) - 1), "".join(rnd.choices(gl, gw, k=rnd.randint(3, 6))))
        out.append((pg, ls))
    return out


def fmt(r): return f"| {r['n']} | {r['nlast']} | {r['last']:.3f} | {r['mid']:.3f} | {r['H']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}) |"


HDR = ["| Text | Pages | Last-line inner words | One-off share, last line | Middle lines | H (95% CI) |", "|---|---:|---:|---:|---:|---|"]

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T434n: are B one-off words the filler that keeps a paragraph's last line from running short?\n",
          "H = share of one-off words (types seen once) among the inner words of paragraphs' last lines minus that of their middle lines. "
          "B pages. 95% CIs from 1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); lang = {l["page"]: l["lang"] for l in L}; ps_all = W.paras(L); ps = [x for x in ps_all if lang[x[0]] == "B"]
        rnd = random.Random(SEED); mv = statistics.mean(len(w) for l in L for w in l["words"])
        own = [w for l in L if l["clean"] and l["ltype"] == "P0" for w in l["words"]]; random.Random(SEED).shuffle(own)
        streams = {"own words": own, "Naibbe": T.naibbe_words(repo), "Timm": T.timm_words(repo)}
        md += [f"### {v}: {len(ps)} B paragraphs\n"] + HDR; ph = []
        for name, st in streams.items():
            for mode in ("greedy", "fit"):
                pw = W.pour(ps_all, st, random.Random(SEED + len(name)), mode, False, mv); cnt = counts_of(pw)
                r = hstat([x for x in pw if lang[x[0]] == "B"], cnt, rnd); ph.append(r["H"]); md.append(f"| {name} poured, {mode} " + fmt(r))
        base = W.pour(ps_all, own, random.Random(SEED + len("own words")), "greedy", False, mv); pl = plant(base, own, random.Random(SEED))
        pr = hstat([x for x in pl if lang[x[0]] == "B"], counts_of(pl), rnd); md.append("| Padding with made-up words " + fmt(pr))
        ok = pr["lo"] > max(ph); bar = (max(ph) + pr["H"]) / 2; res[(v, "ctrl")] = ok; res[(v, "b")] = (max(ph), bar)
        md.append(f"\nControls ({v}): plant CI lower {pr['lo']:+.3f} vs highest pour {max(ph):+.3f}: {'pass' if ok else 'FAIL'}. Bar {bar:+.3f}.\n")
        if phase == "controls" or not ok: continue
        cnt = collections.Counter(w for l in L if l["ltype"].startswith("P") for w in l["words"])
        r = hstat(ps, cnt, rnd); res[(v, "V")] = r
        md += HDR + [f"| Voynich {v}, B " + fmt(r), f"| Voynich {v}, A " + fmt(hstat([x for x in ps_all if lang[x[0]] == "A"], cnt, rnd))]
        md.append("")
    if phase != "controls":
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            if all(res[(v, "V")]["lo"] > res[(v, "b")][0] for v in ("ZL", "IT2a")): verdict = "supported: one-off words gather on paragraphs' last lines"
            elif all(res[(v, "V")]["hi"] < res[(v, "b")][1] for v in ("ZL", "IT2a")): verdict = "refuted: one-off words do not gather on last lines"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434n_controls.md" if phase == "controls" else "t434n.md")).write_text("\n".join(md)); print("\n".join(md))
