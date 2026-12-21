"""T422b: does the squeezed last space (T418d2, ZL only) hold on lines T418d left out, and does it also appear before a plant stem?
Scribe's process: a scribe who sees the edge coming with a word still to write narrows the space before it; a narrow space is what
ZL marks as uncertain (','). The edge can be the right margin or a plant stem drawn before the text, which the pen must stop short of.
T418d2 found the space before a line's last word uncertain 2.2x as often as mid-line spaces of the same page and glyph context, using
only lines without drawing gaps. Lines broken by a drawing were never looked at, so they are held out. If the excess is fitting to
an edge, it shows (a) before the last word at the right margin of those lines and (b) before the last word ahead of a stem. If it is
a trait of the line's last word or of the line end (line-final forms, item 8), it shows in (a) but not, or much less, in (b).
Falsifier: in held-out lines the space before the last word at the margin (k1m) is no more often uncertain than matched mid-line spaces.
Data: ZL only. IT2a marks no uncertain spaces in its text (T418d2), so this is one transcription's reading of the spacing.
Lines: non-final paragraph lines with a drawing gap (T418c's parser). Positions: k1m = the space before the line's last word, when that
word is not right after the gap; k1s = the space before the last word ahead of a gap; the space after the line's first word is left out
of both. Reference: mid-line spaces of the same page's non-final lines: T418d's mid set (lines without gaps) plus the spaces of the gap
lines that touch neither the margin, a gap, nor the line's first or last two words. OR = Mantel-Haenszel odds ratio against the
reference, strata page x left word's last glyph (o; a closer y n r l m s g; other) x right word length (1-2, 3-4, 5+).
Design change before any Voynich rate was read: T418d2's finer strata (left last glyph x right first glyph x length, within page) left
only 68 of 528 k1s strata with any reference space, because many herbal pages are mostly gap lines; a structure-only check and one
shuffled-marks run showed it. 95% CI: pages resampled (1000). The lead's own lines (no gaps) are rerun under these strata as a
descriptive bridge to T418d2 (seen data).
Controls (10 runs each; the Voynich's own gaps, marks shuffled within page and context over reference, k1m and k1s):
  negative: no plant; k1m or k1s reads supported (CI above 1) in at most 1 of 10 each;
  positive: k1m and k1s spaces turned uncertain so their rate about doubles (p = r0 / (1 - r0), r0 the shuffled rate there; T418d2's
  lead is OR 2.24); each read supported in at least 8 of 10.
Rule, fixed before running (A+B pooled, as T418d). Control-failed if a control fails. Margin (k1m): supported (the squeezed last space
holds on held-out lines) if its CI is above 1; refuted if its CI's upper end is below 1.2; else undecided. Stem (k1s): the same bars.
Reading: k1m and k1s supported = fitting to any edge; k1m supported and k1s refuted = a margin or line-end trait; k1m refuted = the lead
does not carry to held-out lines. A and B apart, paragraph-final gap lines, the space after a stem (first word after the gap) and the
space before the penultimate word ahead of a stem are descriptive.
Usage: t422b_stem_squeeze.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t418c_short_line_end import full_lines  # noqa: E402
from t418d_margin_squeeze import OR, gaps, lb, shuffled, table  # noqa: E402

NBOOT, NRUN, SEED = 1000, 10, 4222
POS = ("k1m", "k1s")


def cls(g): return 0 if g == "o" else 1 if g in "ynrlmsg" else 2


def held(L, lgs=("A", "B"), final=False):
    """Records [page, position, '-', (page, context), uncertain] for gap lines: k1m, k1s, descriptive kp (after a stem) and k2s, and
    their ordinary mid-line spaces as reference ('mid')."""
    out = []
    for l in L:
        if l["lg"] not in lgs or not l["gap"] or l["plast"] != final: continue
        t = l["toks"]; n = len(t)
        for j in range(2, n):
            (_, a), (s, b) = t[j - 1], t[j]
            if a is None or b is None or s not in (".", ","): continue
            nxt = t[j + 1][0] if j + 1 < n else None
            if j == n - 1: pos = "k1m"
            elif nxt == "gap": pos = "k1s"
            elif j + 2 < n and t[j + 2][0] == "gap" and nxt in (".", ","): pos = "k2s"
            elif t[j - 1][0] == "gap": pos = "kp"
            elif j == n - 2 or final: continue
            else: pos = "mid"
            out.append([l["page"], pos, "-", (l["page"], cls(a[-1]), lb(len(b))), s == ","])
    return out


def records(L, lgs=("A", "B"), final=False, lead=False):
    """Reference mid spaces plus the held positions; lead=True gives the lead's own lines (no gaps), their k1 renamed 'k1m'."""
    ref = [[p, "k1m" if ps == "k1" else ps, f, (p, cls(c[0]), c[2]), u] for p, ps, f, c, u in gaps(L, lgs) if ps == "mid" or (lead and ps == "k1")]
    hg = held(L, lgs, False); out = ref + [g for g in hg if g[1] == "mid"]
    if lead: return out
    return out + (held(L, lgs, True) if final else [g for g in hg if g[1] != "mid"])


def ci(G, r, pos, nboot=NBOOT):
    by = collections.defaultdict(list)
    for g in G: by[g[0]].append(g)
    tabs = {p: table(v) for p, v in by.items()}; pages = sorted(tabs); v = []
    for _ in range(nboot):
        B = collections.Counter()
        for p in (r.choice(pages) for _ in pages): B.update(tabs[p])
        v.append(OR(B, pos))
    v.sort(); return v[int(.025 * nboot)], v[int(.975 * nboot) - 1]


def rates(G, pos): n = [g for g in G if g[1] == pos]; return sum(g[4] for g in n) / max(len(n), 1), len(n)


def plant(G, r):
    out = [g[:] for g in G]
    for pos in POS:
        r0, _ = rates(out, pos); p = r0 / (1 - r0)
        for g in out:
            if g[1] == pos and not g[4] and r.random() < p: g[4] = True
    return out


def read(lo, hi): return "supported" if lo > 1 else "refuted" if hi < 1.2 else "undecided"


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    ZL = full_lines(repo / "voynich_20261028/data/ZL3b-n.txt"); G = records(ZL)
    md = ["## T422b: the squeezed last space on lines with a drawing gap (ZL only)\n",
          "Uncertain spaces (',') in non-final paragraph lines broken by a drawing gap (left out of T418d). k1m = space before the line's last "
          "word at the margin; k1s = space before the last word ahead of a stem. Reference: mid-line spaces of the same page's non-final lines (gap lines' spaces away from the gap and line ends included). "
          "Mantel-Haenszel OR over page x left last glyph class x right length strata; CI: pages resampled.\n",
          "### Controls (marks shuffled within page and context)\n", "| Control | Run | k1m OR (CI) | k1s OR (CI) |", "|---|---:|---|---|"]
    tally = collections.Counter()
    for kind in ("negative", "doubled rate"):
        for k in range(NRUN):
            rr = random.Random(SEED + 31 * k + len(kind)); X = shuffled(G, rr)
            if kind != "negative": X = plant(X, rr)
            cells = []
            for pos in POS:
                o = OR(X, pos); lo, hi = ci(X, rr, pos, NBOOT // 2); tally[(kind, pos)] += lo > 1; cells.append(f"{o:.2f} ({lo:.2f} to {hi:.2f})")
            if k < 3: md.append(f"| {kind} | {k + 1} | {cells[0]} | {cells[1]} |")
            print(kind, k, cells, file=sys.stderr, flush=True)
    ctl = all(tally[("negative", p)] <= 1 and tally[("doubled rate", p)] >= 8 for p in POS)
    md += ["", "Supported out of 10: " + ", ".join(f"{k} {p} {c}" for (k, p), c in tally.items()),
           f"\nControls: {'pass' if ctl else 'FAIL'} (negative at most 1 of 10, doubled rate at least 8 of 10, for k1m and k1s).\n",
           "### Voynich ZL\n", "| Lines | Layout | Reference rate (n) | Position | Rate (n) | OR | 95% CI | Reading |", "|---|---|---|---|---|---:|---|---|"]
    res = {}
    for lab, lgs, fin in (("non-final gap lines (scored)", ("A", "B"), False), ("non-final gap lines", ("A",), False),
                          ("non-final gap lines", ("B",), False), ("paragraph-final gap lines", ("A", "B"), True)):
        X = records(ZL, lgs, fin); rm, nm = rates(X, "mid")
        for pos in POS + ("k2s", "kp"):
            rp, npos = rates(X, pos)
            if not npos: continue
            o = OR(X, pos); lo, hi = ci(X, r, pos)
            if lab.endswith("(scored)") and pos in POS: res[pos] = (o, lo, hi)
            md.append(f"| {lab} | {'+'.join(lgs)} | {rm:.3f} ({nm}) | {pos} | {rp:.3f} ({npos}) | {o:.2f} | {lo:.2f} to {hi:.2f} | {read(lo, hi)} |")
            print(md[-1], file=sys.stderr, flush=True)
    X = records(ZL, lead=True); o = OR(X, "k1m"); lo, hi = ci(X, r, "k1m")
    md.append(f"| lead's own lines (no gaps; seen in T418d2), these strata | A+B | {rates(X, 'mid')[0]:.3f} ({rates(X, 'mid')[1]}) | k1 | "
              f"{rates(X, 'k1m')[0]:.3f} ({rates(X, 'k1m')[1]}) | {o:.2f} | {lo:.2f} to {hi:.2f} | descriptive |")
    rk = {p: read(res[p][1], res[p][2]) for p in POS}
    if not ctl: v = "control-failed"
    elif rk["k1m"] == "supported": v = ("fitting to any edge (margin and stem)" if rk["k1s"] == "supported" else
                                         "a margin or line-end trait (no squeeze before stems)" if rk["k1s"] == "refuted" else "margin holds; stem undecided")
    elif rk["k1m"] == "refuted": v = "refuted (the squeezed last space does not carry to held-out lines)"
    else: v = "undecided"
    md += ["", f"- k1m OR {res['k1m'][0]:.2f} ({res['k1m'][1]:.2f} to {res['k1m'][2]:.2f}): {rk['k1m']}; k1s OR {res['k1s'][0]:.2f} "
           f"({res['k1s'][1]:.2f} to {res['k1s'][2]:.2f}): {rk['k1s']}. Verdict: {v}.",
           "- One transcription: these are ZL's marks of doubtful spaces; IT2a gives no independent reading of them."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
