"""T439b: where do the missing short last lines of B paragraphs go?

Scribe's process. B paragraphs almost never end on a last line of 1-3 words (T434l: ZL 0 / 13 / 23 of 398 against
41 / 33 / 37 in the own-word pour), with no squeeze, no carried-down words, no longer spellings, no one-off words and no
fillers to show for it (T434l-p). The paragraph's own end adapts, and three ways a scribe could make it differ in where
the missing short endings land. (1) Pad: when the text would stop on a short line he adds a word or two, just enough,
so the missing mass lands on last lines of 4-5 words (fill under .70). (2) Run to the margin: he goes on until the
line is full, so it lands on full last lines (fill .70 or more). (3) Plan: the paragraph's text is fitted as a whole,
and last lines of 4+ words keep their usual spread, so the mass lands in proportion to it.

Statistic. Paragraphs as T434l (P0 lines from a start mark to an end mark on one page, all clean, no drawing gap), with
3+ lines, layout B. fill = last line's width / mean width of the paragraph's other lines. Bins: low = last line of 1-3
words; mid = 4+ words and fill < .70; high = 4+ words and fill >= .70. rho = (V_mid - P_mid) / (P_low - V_low): the share
of the missing low mass that lands in mid, V the Voynich's shares and P the null pour's on the same pages. Null pour:
T434l's own-word greedy pour (each paragraph keeps its word count and line widths), five seeds pooled. 95% CI from
1,000 page bootstraps, pour and Voynich on the same resampled pages.

Plants on the null pour (paragraphs whose last line holds 1-3 words): pad: stream words added until it holds 4; full:
words added while they fit the paragraph's median width; plan: words added up to a width drawn from the pour's own last
lines of 4+ words (scaled to the paragraph's median width). rho_pad, rho_full, rho_plan are their rho against the pour.

Falsifier of padding: rho at or below rho_plan. Competing mechanisms: (2) and (3) above; also a text whose units simply
end on longer runs would look like (3).

Controls (run first). The three plants' rho must separate: rho_pad CI lower > rho_plan, rho_full CI upper < rho_plan,
and rho_plan's CI excludes rho_pad and rho_full, in ZL and IT2a.

Decision rule (fixed before any Voynich number), with a = (rho_full + rho_plan) / 2 and b = (rho_plan + rho_pad) / 2 from
the plants: pad if the Voynich's rho CI lower > b; run to the margin if CI upper < a; plan if the CI lies inside (a, b);
otherwise undecided; a verdict needs ZL and IT2a to agree. A paragraphs reported, descriptive (their foot narrows around
drawings, T434l).

Usage: t439b_paragraph_end_mass.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434l_widows as W  # noqa: E402

NBOOT, SEED, NSEED, HI = 1000, 4392, 5, .70


def bins(ls):
    """(bin, fill) of a paragraph given as its lines of words."""
    oth = [T.width(l) for l in ls[:-1]]; f = T.width(ls[-1]) / statistics.mean(oth)
    return ("low" if len(ls[-1]) <= 3 else "mid" if f < HI else "high"), f


def by_page(ps):
    d = collections.defaultdict(list)
    for pg, ls in ps:
        if len(ls) >= 2: d[pg].append(bins(ls)[0])
    return d


def shares(d, pages):
    c = collections.Counter(b for p in pages for b in d.get(p, [])); n = sum(c.values()) or 1
    return {k: c[k] / n for k in ("low", "mid", "high")}


def rho(dv, dp, pages):
    v, p = shares(dv, pages), shares(dp, pages); den = p["low"] - v["low"]
    return (v["mid"] - p["mid"]) / den if den > 1e-9 else float("nan"), v, p


def rstat(dv, dp, rnd):
    pages = sorted(set(dv) & set(dp)); r, v, p = rho(dv, dp, pages); bs = []
    for _ in range(NBOOT):
        x = rho(dv, dp, [pages[rnd.randrange(len(pages))] for _ in pages])[0]
        if x == x: bs.append(x)
    bs.sort()
    return dict(pages=len(pages), n=sum(len(dv[q]) for q in pages), rho=r, lo=bs[int(.025 * len(bs))], hi=bs[int(.975 * len(bs)) - 1], v=v, p=p)


def pours(ps, own, mv):
    out = []
    for k in range(NSEED):
        po = W.pour(ps, own, random.Random(SEED + 17 * k), "greedy", False, mv)
        out += [(pg, ls) for pg, ls in po if len(ls) >= 3]
    return out


def plant(po, stream, mode, rnd):
    widths = [T.width(ls[-1]) / statistics.median(T.width(l) for l in ls[:-1]) for pg, ls in po if len(ls[-1]) >= 4]
    out, j = [], rnd.randrange(len(stream))
    for pg, ls in po:
        ls = [l[:] for l in ls]
        if len(ls[-1]) <= 3:
            med = statistics.median(T.width(l) for l in ls[:-1]); last = ls[-1]
            tgt = med if mode == "full" else rnd.choice(widths) * med
            while True:
                w = stream[j % len(stream)]
                if mode == "pad":
                    if len(last) >= 4: break
                elif T.width(last) + 1 + len(w) > tgt: break
                last.append(w); j += 1
        out.append((pg, ls))
    return out


def fmt(r): return f"{r['rho']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f})"


def srow(name, r):
    return (f"| {name} | {r['n']} | {r['v']['low']:.3f} | {r['v']['mid']:.3f} | {r['v']['high']:.3f} | {r['p']['low']:.3f} | {r['p']['mid']:.3f} | "
            f"{r['p']['high']:.3f} | {fmt(r)} |")


HDR = ["| Text | Paragraphs | Low | Mid | High | Pour low | Pour mid | Pour high | rho (95% CI) |", "|---|---:|---:|---:|---:|---:|---:|---:|---|"]

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    outd.mkdir(parents=True, exist_ok=True)
    md = ["## T439b: where do the missing short last lines of B paragraphs go?\n",
          "Last-line bins: low = 1-3 words; mid = 4+ words, fill < .70; high = 4+ words, fill >= .70. rho = share of the missing low mass that "
          "lands in mid, against T434l's own-word greedy pour (five seeds) on the same pages. 95% CIs from 1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); rnd = random.Random(SEED); mv = statistics.mean(len(w) for l in L for w in l["words"])
        lay = {l["page"]: l["lang"] for l in L}
        allp = [(pg, ls) for pg, ls in W.paras(L) if len(ls) >= 3]
        own = [w for l in L if l["clean"] and l["ltype"] == "P0" for w in l["words"]]; random.Random(SEED).shuffle(own)
        po_all = pours(allp, own, mv)
        for sub in ("B", "A"):
            ps = [(pg, ls) for pg, ls in allp if lay[pg] == sub]; po = [(pg, ls) for pg, ls in po_all if lay[pg] == sub]; dp = by_page(po)
            if sub == "B":
                md += [f"### {v}, B: {len(ps)} paragraphs of 3+ lines\n", "Plants on the pour (V = plant):\n"] + HDR; rows = {}
                for mode in ("pad", "full", "plan"):
                    r = rstat(by_page(plant(po, own, mode, random.Random(SEED + len(mode)))), dp, rnd); rows[mode] = r
                    md.append(srow(f"plant: {mode}", r))
                pa, fu, pl = rows["pad"], rows["full"], rows["plan"]
                ok = pa["lo"] > pl["rho"] and fu["hi"] < pl["rho"] and pl["lo"] > fu["rho"] and pl["hi"] < pa["rho"]
                a, b = (fu["rho"] + pl["rho"]) / 2, (pl["rho"] + pa["rho"]) / 2; res[(v, "ctrl")] = ok; res[(v, "ab")] = (a, b)
                md.append(f"\nControls ({v}): {'pass' if ok else 'FAIL'}. a = {a:.3f}, b = {b:.3f}.\n")
                if phase == "controls" or not ok: break
            r = rstat(by_page(ps), dp, rnd); res[(v, sub)] = r
            md += ([f"### {v}, Voynich\n"] + HDR if sub == "B" else []) + [srow(f"Voynich {v}, {sub}" + (" (descriptive)" if sub == "A" else ""), r)]
        md.append("")
    if phase != "controls":
        verdict = "control-failed"
        if all(res.get((v, "ctrl")) for v in ("ZL", "IT2a")):
            vs = []
            for v in ("ZL", "IT2a"):
                a, b = res[(v, "ab")]; r = res[(v, "B")]
                vs.append("pad" if r["lo"] > b else "margin" if r["hi"] < a else "plan" if a < r["lo"] and r["hi"] < b else "undecided")
            verdict = {"pad": "supported: padded just past a short line", "margin": "run to the margin",
                       "plan": "planned: the mass lands in proportion"}.get(vs[0], "undecided") if vs[0] == vs[1] else "undecided"
            md.append(f"- Per transcription: ZL {vs[0]}, IT2a {vs[1]}")
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t439b_controls.md" if phase == "controls" else "t439b.md")).write_text("\n".join(md)); print("\n".join(md))
