"""T434i: does a page's text stop where its last paragraph ends, or where the page runs out?

Scribe's process. Nearly every Voynich page ends on a paragraph end (ZL 204 of 206 pages, IT2a 206). Two ways to get
that. (a) Content first: the scribe knows how much text belongs on the page and writes whole paragraphs; the page's last
line ends naturally, as short as any other paragraph's last line (T178: paragraph-final lines run to about .65 of the
others). (b) Space first: he writes until the page (or the space left by the drawing) runs out and closes the paragraph
there; the page's last line is then cut by the page, not by the text, and runs as full as an ordinary line.

Statistic. Paragraphs: runs of P0 lines from a paragraph start to a paragraph end on one page, at least 3 lines, whose
last line and at least 2 other lines are clean and without a drawing gap. fill = width of the last line / mean width of
the paragraph's other clean, gap-free lines (EVA characters, one per space). On pages with at least two such paragraphs,
of which the page's last paragraph is one: D_p = fill(last paragraph) - mean fill(the page's other paragraphs);
D = mean over pages. 95% CI from 1,000 page bootstraps.

Falsifier for (b): D near 0 or below. Competing mechanism: the last paragraph sits lower on the page, where drawings or
the page edge narrow the lines; fill divides by the paragraph's own other lines, which share that narrowing.

Controls (run first). Positive: on a share s of pages, the page's last line is given the width of a random other line
of its own paragraph (the page ran out mid-paragraph): s = .5 must give D CI lower > 0; s = 1 gives E1. Negative: the last
paragraph's fill replaced by the fill of a random other paragraph of the same page: D CI must include 0.

Decision rule (fixed before any Voynich number). Supported (the page runs out: last lines are fuller) if D CI lower > 0
in both ZL and IT2a. Refuted (pages hold whole paragraphs that end as others do; fewer than about a quarter of pages cut)
if D CI upper < E1 / 4 in both. Otherwise undecided. Naibbe and Timm have no pages (Timm has paragraph-final lines but
runs one page of text), so there is no generator comparison; the question is about how the pages were made, not about
the word system.

Usage: t434i_page_end.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402

NBOOT, SEED = 1000, 4349


def ok(l): return l["clean"] and not l["gap"] and l["ltype"] == "P0"


def paragraphs(L):
    """Per page, the list of paragraphs (lists of line indices) in order; P0 lines only, split at start and end marks."""
    by = collections.OrderedDict()
    cur, pg = None, None
    for i, l in enumerate(L):
        if l["ltype"] != "P0": continue
        if l["page"] != pg: pg = l["page"]; by[pg] = []; cur = None
        if l["pstart"] or cur is None: cur = []; by[pg].append(cur)
        cur.append(i)
        if l["pend"]: cur = None
    return by


def fills(L, by):
    """page -> (fill of the page's last paragraph, [fills of the other paragraphs], last-paragraph info) for usable pages."""
    out = {}
    for pg, ps in by.items():
        f = []
        for k, p in enumerate(ps):
            if len(p) < 3 or not L[p[-1]]["pend"] or not ok(L[p[-1]]): f.append(None); continue
            oth = [T.width(L[i]["words"]) for i in p[:-1] if ok(L[i])]
            f.append((T.width(L[p[-1]]["words"]) / statistics.mean(oth), oth) if len(oth) >= 2 else None)
        if not ps or f[-1] is None: continue
        others = [x[0] for x in f[:-1] if x is not None]
        if others: out[pg] = (f[-1][0], others, f[-1][1])
    return out


def dstat(fl, rnd):
    pages = sorted(fl)
    def d(ps): return statistics.mean(fl[p][0] - statistics.mean(fl[p][1]) for p in ps)
    bs = sorted(d([pages[rnd.randrange(len(pages))] for _ in pages]) for _ in range(NBOOT))
    return dict(pages=len(pages), D=d(pages), lo=bs[25], hi=bs[974], last=statistics.mean(fl[p][0] for p in pages),
                other=statistics.mean(statistics.mean(fl[p][1]) for p in pages),
                full_last=sum(fl[p][0] >= .9 for p in pages) / len(pages),
                full_other=sum(x >= .9 for p in pages for x in fl[p][1]) / sum(len(fl[p][1]) for p in pages))


def plant_cut(fl, share, rnd):
    out = {}
    for p, (f, others, oth_w) in fl.items():
        if rnd.random() < share: f = rnd.choice(oth_w) / statistics.mean(oth_w)
        out[p] = (f, others, oth_w)
    return out


def plant_swap(fl, rnd): return {p: (rnd.choice(o), o, w) for p, (f, o, w) in fl.items()}


def fmt(r): return (f"| {r['pages']} | {r['last']:.3f} | {r['other']:.3f} | {r['full_last']:.2f} | {r['full_other']:.2f} | "
                    f"{r['D']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}) |")


HDR = ["| Text | Pages | Fill, page's last paragraph | Fill, other paragraphs | Share >= .9, last | Share >= .9, other | D (95% CI) |",
       "|---|---:|---:|---:|---:|---:|---|"]

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T434i: does a page's text stop where its last paragraph ends, or where the page runs out?\n",
          "fill = last line's width / mean width of the paragraph's other lines. D = fill of the page's last paragraph minus the mean fill "
          "of the page's other paragraphs, averaged over pages. 95% CIs from 1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); by = paragraphs(L); fl = fills(L, by); rnd = random.Random(SEED)
        md += [f"### {v}\n"] + HDR; rows = {}
        for name, f2 in (("Negative: last fill swapped with another paragraph's", plant_swap(fl, random.Random(SEED))),
                         ("Positive: half the pages cut mid-paragraph", plant_cut(fl, .5, random.Random(SEED))),
                         ("Calibration: every page cut mid-paragraph", plant_cut(fl, 1.0, random.Random(SEED)))):
            r = dstat(f2, rnd); rows[name[:3]] = r; md.append(f"| {name} " + fmt(r))
        c_ok = rows["Neg"]["lo"] <= 0 <= rows["Neg"]["hi"] and rows["Pos"]["lo"] > 0
        res[(v, "ctrl")] = c_ok; res[(v, "E1")] = rows["Cal"]["D"]
        md.append(f"\nControls ({v}): {'pass' if c_ok else 'FAIL'}. E1 = {rows['Cal']['D']:+.3f}; refute bar E1/4 = {rows['Cal']['D'] / 4:+.3f}.\n")
        if phase == "controls" or not c_ok: continue
        r = dstat(fl, rnd); res[(v, "V")] = r
        md += HDR + [f"| Voynich {v} " + fmt(r)]
        for lay in ("A", "B"):
            sub = {p: x for p, x in fl.items() if next(l["lang"] for l in L if l["page"] == p) == lay}
            if len(sub) >= 5: md.append(f"| Voynich {v}, {lay} " + fmt(dstat(sub, rnd)))
        md.append("")
    if phase != "controls":
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            V = [res[(v, "V")] for v in ("ZL", "IT2a")]
            if all(x["lo"] > 0 for x in V): verdict = "supported: the page runs out; its last lines are fuller than other paragraph ends"
            elif all(res[(v, "V")]["hi"] < res[(v, "E1")] / 4 for v in ("ZL", "IT2a")):
                verdict = "refuted: pages hold whole paragraphs whose last lines end as others do"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434i_controls.md" if phase == "controls" else "t434i.md")).write_text("\n".join(md)); print("\n".join(md))
