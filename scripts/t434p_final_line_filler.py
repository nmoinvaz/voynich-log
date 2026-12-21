"""T434p: does the scribe pad a short last line with the zodiac scribe's filler words?

Scribe's process. T434l: paragraphs almost never end on a line of 1-3 words; in B no words were moved down (the lines above
are full), and T434m found no longer spellings (undecided between padding and nothing). T434n found no one-off filler. The
zodiac scribe fills a wide space with a short second word, `ar`, `am`, `al`, `dy` or `arar` (T435). If the same habit pads
short last lines, those words gather on paragraphs' last lines.

Statistic. Paragraphs as in T434l (P0, start to end mark, all lines clean and gap-free), at least 3 lines. Inner words =
all but a line's first and last word. Filler = one of T435's set {ar, am, al, dy, arar}. H = filler share among the inner
words of the last line minus that of the middle lines (neither first nor last), pooled per page; 95% CI from 1,000 page
bootstraps. B pages scored (where the lines above short last lines are full); A reported. Also reported: the same with
any word of at most 2 glyphs as filler.

Pours (T434l's; own words shuffled, Naibbe, Timm; greedy and fit). Positive control: on the own-word greedy pour,
paragraphs whose last line holds 1-3 words get filler words (drawn by the stream's own counts of the set, +1) inserted
before its final word until it holds 4 words.

Falsifier: H at the pours' level. Competing mechanism: the closing phrase of a paragraph using these short words for
content reasons. It would raise H too, so a positive H is read with T434m's lean, not alone.

Controls (run first): the plant's H CI lower > the highest pour H. Bar = (highest pour H + plant H) / 2.

Decision rule (fixed before any Voynich number), B pages, both ZL and IT2a: supported (short last lines padded with
filler) if H CI lower > the highest pour H; refuted if H CI upper < Bar; otherwise undecided.

Usage: t434p_final_line_filler.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434l_widows as W  # noqa: E402
import t434c_restart_after_stem as C  # noqa: E402

NBOOT, SEED = 1000, 4356
FILL = ("ar", "am", "al", "dy", "arar")


def is_fill(w, mode): return w in FILL if mode == "set" else len(C.G1.findall(w)) <= 2


def hstat(ps, mode, rnd):
    by = collections.defaultdict(lambda: [0, 0, 0, 0])
    for pg, ls in ps:
        if len(ls) < 3: continue
        a = [w for w in ls[-1][1:-1]]; b = [w for l in ls[1:-1] for w in l[1:-1]]
        t = by[pg]; t[0] += sum(is_fill(w, mode) for w in a); t[1] += len(a); t[2] += sum(is_fill(w, mode) for w in b); t[3] += len(b)
    pages = [p for p in by if by[p][1] and by[p][3]]
    def h(pp):
        s = [sum(by[p][i] for p in pp) for i in range(4)]; return s[0] / s[1] - s[2] / s[3]
    bs = sorted(h([pages[rnd.randrange(len(pages))] for _ in pages]) for _ in range(NBOOT))
    s = [sum(by[p][i] for p in pages) for i in range(4)]
    return dict(n=len(pages), H=h(pages), lo=bs[25], hi=bs[974], last=s[0] / s[1], mid=s[2] / s[3], nlast=s[1])


def plant(ps, stream, rnd):
    freq = collections.Counter(stream); fw = [freq[f] + 1 for f in FILL]; out = []
    for pg, ls in ps:
        ls = [list(l) for l in ls]
        if len(ls) >= 3 and len(ls[-1]) <= 3:
            while len(ls[-1]) < 4: ls[-1].insert(max(1, len(ls[-1]) - 1), rnd.choices(FILL, fw)[0])
        out.append((pg, ls))
    return out


def fmt(r): return f"| {r['n']} | {r['nlast']} | {r['last']:.3f} | {r['mid']:.3f} | {r['H']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}) |"


HDR = ["| Text | Pages | Last-line inner words | Filler share, last line | Middle lines | H (95% CI) |", "|---|---:|---:|---:|---:|---|"]

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T434p: does the scribe pad a short last line with the zodiac scribe's filler words?\n",
          "H = share of filler words (ar, am, al, dy, arar; T435) among the inner words of paragraphs' last lines minus that of their middle lines. "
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
                pw = W.pour(ps_all, st, random.Random(SEED + len(name)), mode, False, mv)
                r = hstat([x for x in pw if lang[x[0]] == "B"], "set", rnd); ph.append(r["H"]); md.append(f"| {name} poured, {mode} " + fmt(r))
        base = W.pour(ps_all, own, random.Random(SEED + len("own words")), "greedy", False, mv); pl = plant(base, own, random.Random(SEED))
        pr = hstat([x for x in pl if lang[x[0]] == "B"], "set", rnd); md.append("| Padding with filler words " + fmt(pr))
        ok = pr["lo"] > max(ph); bar = (max(ph) + pr["H"]) / 2; res[(v, "ctrl")] = ok; res[(v, "b")] = (max(ph), bar)
        md.append(f"\nControls ({v}): plant CI lower {pr['lo']:+.3f} vs highest pour {max(ph):+.3f}: {'pass' if ok else 'FAIL'}. Bar {bar:+.3f}.\n")
        if phase == "controls" or not ok: continue
        r = hstat(ps, "set", rnd); res[(v, "V")] = r
        md += HDR + [f"| Voynich {v}, B " + fmt(r), f"| Voynich {v}, A " + fmt(hstat([x for x in ps_all if lang[x[0]] == "A"], "set", rnd)),
                     f"| Voynich {v}, B, any word of 1-2 glyphs " + fmt(hstat(ps, "short", rnd)),
                     f"| Own-word greedy pour, B, any word of 1-2 glyphs " + fmt(hstat([x for x in base if lang[x[0]] == "B"], "short", rnd))]
        md.append("")
    if phase != "controls":
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            if all(res[(v, "V")]["lo"] > res[(v, "b")][0] for v in ("ZL", "IT2a")): verdict = "supported: short last lines are padded with filler words"
            elif all(res[(v, "V")]["hi"] < res[(v, "b")][1] for v in ("ZL", "IT2a")): verdict = "refuted: filler words do not gather on last lines"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434p_controls.md" if phase == "controls" else "t434p.md")).write_text("\n".join(md)); print("\n".join(md))
