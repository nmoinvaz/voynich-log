"""Tables of T531. Usage: t531_report.py REPO BIBLES WORK DL OUTDIR (results/t531)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t448_abbreviated_latin as T448  # noqa: E402

SC = T448.SC
out = Path(sys.argv[5]); R = json.load(open(out / "t531.json"))
V, f, h = R["voynich"], R["chosen"]["f"], R["chosen"]["h"]
SEEDS = range(580, 585)
RUNS = {L: [R["verdict_runs"][f"{L}|{h}|{f}|{i}"] for i in SEEDS] for L in "AB"}
md = []


def P(*lines): md.extend(lines)


def med(xs, get): return statistics.median(map(get, xs))


def row(x, miss):
    g = x["gates"]
    return (f"{g['edge']:+.3f} | {g['single']:.1%} | {g['h1c']:.3f} / {g['h1g']:.3f} | {g['h2c']:.3f} / {g['h2g']:.3f} | "
            f"{x['split']:.1%} | {x['near']:+.1%} | {x['tok_R']:.1f} | {x['typ_R']:.1f} | {miss}")


def table(*head): P("| " + " | ".join(head) + " |", "|---" + "|---:" * (len(head) - 1) + "|")


P("## T531: the combined cipher scribe", "",
  "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. r2, m .25, s 2, "
  "strict r .05, q .70 (B) and .50 (A). Plan: `plan.md`; controls: `controls.md`.", "",
  "### Grid on B, fit seeds 480-482 (medians; reader: lowest seed)", "")
table("f", "h", "Reader", "T448 missed", "Near-repeat", "Edge MI excess", "Split share", "Traits missed by seed")
for k, c in R["cells"].items():
    cf, ch = map(float, k.split("|"))
    xs = [R["fit"][f"B|{ch}|{cf}|{i}"] for i in range(480, 483)]
    mark = " (chosen)" if (cf, ch) == (f, h) else ""
    P(f"| {cf}{mark} | {ch} | {c['low']:.2%} | {c['misses']} | {c['near']:+.1%} | {med(xs, lambda x: x['gates']['edge']):+.3f} | "
      f"{med(xs, lambda x: x['split']):.1%} | " + "; ".join(", ".join(x["misses"]) or "none" for x in xs) + " |")
P("", f"Chosen: f {f}, h {h}.")
for L in "BA":
    P("", f"### Section {L}, verdict seeds 580-584" + (" (held out)" if L == "A" else ""), "")
    table("Text", "Reader", "Edge MI excess", "Singletons", "H1 chars / glyphs", "h2 chars / glyphs", "Split share",
          "Near-repeat", "Slot regular tokens", "Slot regular types", "T448 missed")
    P(f"| Voynich {L} | - | {row(V[L], '-')} |")
    P(*(f"| Seed {i} | {x['recovered']:.2%} | {row(x, len(x['misses']))} |" for i, x in zip(SEEDS, RUNS[L])))
    mid = {k: med(RUNS[L], lambda x: x[k]) for k in ("split", "near", "tok_R", "typ_R")}
    mid["gates"] = {k: med(RUNS[L], lambda x: x["gates"][k]) for k in V[L]["gates"]}
    P(f"| Median | {med(RUNS[L], lambda x: x['recovered']):.2%} | {row(mid, med(RUNS[L], lambda x: len(x['misses'])))} |")
P("", "`gates.py` measures, split share, and T518's slot-regular shares (percent). Edge MI excess here is `gates.py`'s; "
  "the T448 edge trait below is measured differently.", "", "### T448 traits: median, and seeds matching", "")
table("Trait", "Voynich A", "Cipher A", "Seeds A", "Voynich B", "Cipher B", "Seeds B")
for k in T448.KEYS:
    cells = []
    for L in "AB":
        xs = [x["t448"][k] for x in RUNS[L]]
        m = tuple(statistics.median(x[n] for x in xs) for n in (0, 1)) if k == "drift" else statistics.median(xs)
        cells += [T448.fmt(k, V[L]["t448"][k]), T448.fmt(k, m), f"{sum(k not in x['misses'] for x in RUNS[L])}/5"]
    P(f"| {SC.LABEL[k]} | " + " | ".join(cells) + " |")
P("", "Traits missed:", "", *(f"- {L} seed {i}: {', '.join(x['misses']) or 'none'}" for L in "BA" for i, x in zip(SEEDS, RUNS[L])))
P("", "## Verdict", "", f"- Median misses: B {R['median_misses']['B']} (favored needs at most 2, refuted 5 or more), "
  f"A {R['median_misses']['A']} (favored needs at most 3).",
  f"- Lowest recovery over the ten verdict texts: {min(x['recovered'] for L in 'AB' for x in RUNS[L]):.2%}.",
  f"- Verdict: **{R['verdict']}**")
P("", "## Reading (exploratory, decides nothing)", "",
  "- B's miss count is T509's: 3. Word-pair MI, near-repeats and drift are now matched; edge MI, R and types per 10k are not.",
  "- Edge MI and R miss on all ten texts. T522 lost both under strict revisions alone.",
  "- Types per 10k miss on all five B texts (3,114 against 2,307). T522's revisions alone gave 2,471 and T525's habit alone 2,901 (h .5).",
  "- A has 4 median misses. It takes drift and word pairs; halves and near-repeats are matched on only 2 of 5 seeds.",
  "- Split share stays low: B 27.7% against 41.2%, A 17.1% against 33.2%.",
  "- The chosen cell has h at the top of the grid. It had 2 median misses on the fit seeds and 3 on fresh seeds.",
  "- Two cells tied at 2 fit misses (f .08 h .4 and f .10 h .33); near-repeat distance decided.",
  "", "Graph: `t531.svg` (`scripts/t531_graph.py`).")
(out / "t531.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
