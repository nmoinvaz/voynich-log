"""T422g (exploratory): is ZL's doubtful last space a gutter effect of the images rather than the scribe's spacing?
Competing process: on a verso the line ends at the gutter, where the vellum curves into the binding and photographs are hardest to
read; a transcriber doubts spaces there more. On a recto the line ends at the outer edge. A squeezing scribe narrows the last space on
both sides alike. Gutter effect predicts the k1 excess mostly on versos; squeezing predicts it on rectos too.
Falsifier of squeezing (as against the gutter): rectos show no k1 excess while versos do.
Exploratory: every line was seen in aggregate (T418d2, T422b); only the split by side is new. ZL only.
Spaces as T422e: k1 = space before the last word of non-final lines (with and without gaps); reference = T422b's mid-line spaces;
Mantel-Haenszel OR, strata page x left last glyph class x right length (page is inside the strata, so each side is compared with its
own pages' mid-line spaces); CIs: pages resampled (1000). Side from the folio (r / v; panels take their folio's side).
Controls (10 runs, marks shuffled within page and context): negative, CI above 1 in at most 1 of 10 per side; k1 rate doubled, CI
above 1 in at least 8 of 10 per side.
Rule, fixed before running: squeeze-compatible if the recto OR's CI is above 1; gutter effect if the recto CI's upper end is below 1.2
while the verso CI is above 1; else undecided. Control-failed if a control misses its bar. Recto / verso ratio descriptive.
Usage: t422g_last_space_side.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t418a_recto_head import side  # noqa: E402
from t418c_short_line_end import full_lines  # noqa: E402
from t418d_margin_squeeze import OR, shuffled  # noqa: E402
from t422b_stem_squeeze import ci, records  # noqa: E402
from t422e_last_space_word import k1s  # noqa: E402

NRUN, SEED = 10, 4227


def by_side(G): return {s: [g for g in G if side(g[0])[1] == s] for s in "rv"}


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    ZL = full_lines(repo / "voynich_20261028/data/ZL3b-n.txt")
    G = [g for g in records(ZL, lead=True) if g[1] == "mid"] + [g[:5] for g in k1s(ZL)]
    md = ["## T422g (exploratory): doubtful last spaces on rectos and versos (ZL only)\n",
          "k1 = space before the last word of non-final lines; reference = mid-line spaces of the same page. Mantel-Haenszel OR, strata "
          "page x left last glyph class x right length; CI: pages resampled. On a verso the line ends at the gutter.\n",
          "### Controls (marks shuffled within page and context; 10 runs)\n", "| Side | Negative: CI above 1 | Doubled k1 rate: CI above 1 |", "|---|---:|---:|"]
    tally = collections.Counter()
    for kind in ("negative", "doubled"):
        for k in range(NRUN):
            rr = random.Random(SEED + 43 * k + len(kind)); X = shuffled(G, rr)
            if kind == "doubled":
                kk = [x for x in X if x[1] == "k1m"]; r0 = sum(x[4] for x in kk) / len(kk); p = r0 / (1 - r0)
                for x in kk:
                    if not x[4] and rr.random() < p: x[4] = True
            for s, S in by_side(X).items(): tally[(kind, s)] += ci(S, rr, "k1m", 500)[0] > 1
            print(kind, k, file=sys.stderr, flush=True)
    for s, nm in (("r", "recto"), ("v", "verso")): md.append(f"| {nm} | {tally[('negative', s)]}/10 | {tally[('doubled', s)]}/10 |")
    ctl = all(tally[("negative", s)] <= 1 and tally[("doubled", s)] >= 8 for s in "rv")
    md += ["", f"Controls: {'pass' if ctl else 'FAIL'}.\n", "### Voynich ZL\n", "| Side | Pages | k1 rate (n) | Mid rate (n) | OR | 95% CI |", "|---|---:|---|---|---:|---|"]
    res = {}
    for s, S in by_side(G).items():
        k = [g for g in S if g[1] == "k1m"]; m = [g for g in S if g[1] == "mid"]; o = OR(S, "k1m"); lo, hi = ci(S, r, "k1m"); res[s] = (o, lo, hi)
        md.append(f"| {'recto' if s == 'r' else 'verso'} | {len({g[0] for g in S})} | {sum(g[4] for g in k) / len(k):.3f} ({len(k)}) | "
                  f"{sum(g[4] for g in m) / len(m):.3f} ({len(m)}) | {o:.2f} | {lo:.2f} to {hi:.2f} |")
    v = ("control-failed" if not ctl else "squeeze-compatible (rectos show it too)" if res["r"][1] > 1 else
         "gutter effect" if res["r"][2] < 1.2 and res["v"][1] > 1 else "undecided")
    md += ["", f"- Recto OR {res['r'][0]:.2f} ({res['r'][1]:.2f} to {res['r'][2]:.2f}), verso {res['v'][0]:.2f} ({res['v'][1]:.2f} to {res['v'][2]:.2f}); "
           f"recto / verso {res['r'][0] / res['v'][0]:.2f}: {v} (exploratory)."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
