"""T439e: on paragraphs T439b did not use, do B paragraphs' last lines gather near half a line?

Scribe's process. T439b2 (exploratory) found B paragraphs' last lines peak at .5-.7 of a full line, with few short and
fewer full last lines than a pour (ZL fill .4-.7: .56 vs .32 in the pour; plan plant .45). If the scribe closes a
paragraph about the middle of a line (a visible paragraph end, neither a stub nor a full line), the same hump should
appear on B paragraphs that T439b and T439b2 never looked at: those left out because a line holds an uncertain reading.
If the hump came from chance in the 273 / 344 paragraphs seen, the held-out ones show the pour's shape or the plan plant's.

Statistic. Held-out paragraphs: P0 lines from a start mark to an end mark on one page, 3+ lines, layout B, no drawing
gap, at least one line not clean (so none was in T439b). Widths count every token as transcribed (uncertain glyphs
included), one unit per space. fill = last line's width / mean width of the other lines. H = Voynich share of last lines
with fill in [.4, .7) minus the null pour's share on the same paragraphs. Null pour: T434l's own-word greedy pour (clean
words shuffled; each paragraph keeps its token count and line widths), five seeds pooled. 95% CI from 1,000 page
bootstraps, pour and Voynich on the same resampled pages. Full last lines (fill >= .9) reported, descriptive.

Falsifier: H at or below the plan plant's H (the hump is no more than a proportional end).
Competing mechanisms: a plan that only removes short last lines (plan plant); padding to 4 words (pad plant).

Controls (run first). Plan plant on the held-out pour (T439b's plan: last lines of 1-3 words extended to a width drawn
from the pour's own 4+-word last lines): H_plan's CI must exclude 0. Null: a second pour (five other seeds) scored
against the first: H CI must include 0.

Decision rule (fixed before any held-out Voynich number). Supported (last lines gather near half a line) if H CI lower
> H_plan in both ZL and IT2a; refuted if H CI upper < H_plan in both; otherwise undecided.

Usage: t439e_half_line_holdout.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434i_page_end as I  # noqa: E402
import t434l_widows as W  # noqa: E402
import t439b_paragraph_end_mass as P  # noqa: E402

NBOOT, SEED, LO, HI = 1000, 4396, .4, .7


def held_out(L):
    out = []
    for pg, ps in I.paragraphs(L).items():
        for p in ps:
            if len(p) < 3 or not (L[p[0]]["pstart"] and L[p[-1]]["pend"]) or L[p[0]]["lang"] != "B": continue
            if any(L[i]["gap"] for i in p) or all(L[i]["clean"] for i in p): continue
            out.append((pg, [L[i]["toks"] for i in p]))
    return out


def fill(ls): return T.width(ls[-1]) / statistics.mean(T.width(l) for l in ls[:-1])


def by_page(ps):
    d = collections.defaultdict(list)
    for pg, ls in ps:
        if len(ls) >= 2: d[pg].append(fill(ls))
    return d


def share(d, pages, lo, hi):
    v = [f for p in pages for f in d.get(p, [])]
    return sum(lo <= f < hi for f in v) / len(v) if v else float("nan")


def hstat(dv, dp, rnd, lo=LO, hi=HI):
    pages = sorted(set(dv) & set(dp)); h = lambda pp: share(dv, pp, lo, hi) - share(dp, pp, lo, hi)
    bs = sorted(x for x in (h([pages[rnd.randrange(len(pages))] for _ in pages]) for _ in range(NBOOT)) if x == x)
    return dict(pages=len(pages), n=sum(len(dv[p]) for p in pages), H=h(pages), lo=bs[int(.025 * len(bs))], hi=bs[int(.975 * len(bs)) - 1],
                v=share(dv, pages, lo, hi), p=share(dp, pages, lo, hi))


def pours(ps, own, mv, base):
    out = []
    for k in range(5):
        out += [(pg, ls) for pg, ls in W.pour(ps, own, random.Random(base + 17 * k), "greedy", False, mv) if len(ls) >= 3]
    return out


def fmt(r): return f"{r['H']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f})"


if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T439e: on held-out B paragraphs, do last lines gather near half a line?\n",
          "H = share of last lines with fill in [.4, .7) minus the own-word pour's share on the same paragraphs; held-out = B paragraphs with "
          "an uncertain reading (never used by T439b). 95% CIs from 1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); rnd = random.Random(SEED); mv = statistics.mean(len(w) for l in L for w in l["words"])
        ps = held_out(L); own = [w for l in L if l["clean"] and l["ltype"] == "P0" for w in l["words"]]; random.Random(SEED).shuffle(own)
        po = pours(ps, own, mv, SEED); dp = by_page(po)
        md += [f"### {v}: {len(ps)} held-out paragraphs on {len({pg for pg, _ in ps})} pages\n",
               "| Text | Paragraphs | Share in [.4, .7) | Pour share | H (95% CI) |", "|---|---:|---:|---:|---|"]
        pl = hstat(by_page(P.plant(po, own, "plan", random.Random(SEED + 4))), dp, rnd)
        nu = hstat(by_page(pours(ps, own, mv, SEED + 1000)), dp, rnd)
        for name, r in (("plan plant", pl), ("second pour (null)", nu)):
            md.append(f"| {name} | {r['n']} | {r['v']:.3f} | {r['p']:.3f} | {fmt(r)} |")
        ok = pl["lo"] > 0 and nu["lo"] <= 0 <= nu["hi"]; res[(v, "ctrl")] = ok; res[(v, "plan")] = pl["H"]
        md.append(f"\nControls ({v}): {'pass' if ok else 'FAIL'}. Bar H_plan {pl['H']:+.3f}.\n")
        if phase == "controls" or not ok: continue
        r = hstat(by_page(ps), dp, rnd); res[(v, "V")] = r; f9 = hstat(by_page(ps), dp, rnd, .9, 99)
        md += [f"| Voynich {v}, held out | {r['n']} | {r['v']:.3f} | {r['p']:.3f} | {fmt(r)} |", "",
               f"Descriptive: full last lines (fill >= .9) {f9['v']:.3f} vs pour {f9['p']:.3f}, difference {fmt(f9)}.", ""]
    if phase != "controls":
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            if all(res[(v, "V")]["lo"] > res[(v, "plan")] for v in ("ZL", "IT2a")): verdict = "supported: last lines gather near half a line"
            elif all(res[(v, "V")]["hi"] < res[(v, "plan")] for v in ("ZL", "IT2a")): verdict = "refuted: no hump beyond a plain plan"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t439e_controls.md" if phase == "controls" else "t439e.md")).write_text("\n".join(md)); print("\n".join(md))
