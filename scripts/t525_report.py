"""Tables of T525 from t525.json. Usage: t525_report.py RESULTS_DIR (results/t525)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t525.json"))
V, med = R["voynich"], statistics.median
TITLE = {"table": "Reading 1, the issue's rule: inside the chart's table",
         "card": "Reading 2, not the issue's rule: the habit takes the card's place"}


def runs(tag, rd, L, h):
    return [x for j, x in sorted(R[tag].items()) if (p := j.split("|"))[0] == rd and p[1] == L and float(p[2]) == h]


def row(name, r):
    n = sum(x["habit"] for x in r)
    return (f"| {name} | {med(x['near'] for x in r):+.1%} | {med(x['gates']['edge'] for x in r):+.3f} | {min(x['recovered'] for x in r):.2%} | "
            f"{med(x['split'] for x in r):.1%} | {med(len(x['misses']) for x in r):g} | {n // len(r):,} | "
            + (f"{sum(x['no choice'] for x in r) / n:.1%} |" if n else "- |"))


HEAD = ["| Text | Near-repeat excess | Edge MI excess | Reader, lowest | Split share | T448 missed | Habit occasions | No choice |",
        "|---" + "|---:" * 7 + "|"]
vrow = lambda L: f"| Voynich {L} | {V[L]['near']:+.1%} | {V[L]['gates']['edge']:+.3f} | - | {V[L]['split']:.1%} | - | - | - |"
md = ["## T525: nearest spelling chosen only inside the table the chart gives", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. W = 5.",
      "Cells are medians over seeds; the reader column is the lowest seed. Habit occasions are the mean per text.",
      "No choice is the share of habit occasions with only one allowed spelling.", "",
      f"The table file has {R['table codes'][0]} rows and {R['table codes'][1]} distinct codes: one spelling per table, role and letter.",
      f"Under reading 1, texts byte-identical to h 0, of {R['identical to h 0']['of']}: "
      + ", ".join(f"h {h} {n}" for h, n in R["identical to h 0"].items() if h != "of") + "."]
for rd in ("table", "card"):
    best, c = R["chosen"][rd], R["checks"][rd]
    md += ["", f"### {TITLE[rd]}", "", "Fit on B, seeds 480-482", ""] + HEAD + [vrow("B")]
    md += [row(f"B, h {h}", runs("fit", rd, "B", h)) for h in (0, .1, .25, .5, 1.0)]
    md += ["", f"Chosen h: {best}. Verdict seeds 560-564", ""] + HEAD
    for L in "BA":
        base = runs("verdict_runs", "table", L, 0)
        md += [vrow(L), row(f"{L}, h 0", base), row(f"{L}, h {best}", runs("verdict_runs", rd, L, best))]
    md += ["", "Range over seeds at the chosen h:", "", "| Layout | Near-repeat excess | Edge MI excess |", "|---|---:|---:|"]
    for L in "BA":
        r = runs("verdict_runs", rd, L, best)
        n, e = [x["near"] for x in r], [x["gates"]["edge"] for x in r]
        md.append(f"| {L} | {min(n):+.1%} to {max(n):+.1%} | {min(e):+.3f} to {max(e):+.3f} |")
    yes = lambda d: ", ".join(f"{L} {'yes' if v else 'no'}" for L, v in sorted(d.items()))
    md += ["", f"- near-repeats within 25% of Voynich: {yes(c['near within 25%'])}",
           f"- edge excess within 25% of Voynich: {yes(c['edge within 25%'])}",
           f"- median B T448 misses at most 3: {'yes' if c['B misses'] <= 3 else 'no'} ({c['B misses']:g})",
           f"- h with B near-repeats above 0, edge within 25% and the reader at 99% or more: "
           f"{', '.join(map(str, c['h with near above 0 and edge within 25%'])) or 'none'}",
           f"- the issue's rule reads: {c['rule']}"]
for rd in ("table", "card"):
    best = R["chosen"][rd]
    for L in "BA":
        md += ["", f"### T448 traits, {rd} reading, layout {L}: median, and seeds matching", "",
               f"| Trait | Voynich | h 0 | h {best} |", "|---|---:|---:|---:|"]
        for k in T448.KEYS:
            t = V[L]["t448"][k]; cells = []
            for r in (runs("verdict_runs", "table", L, 0), runs("verdict_runs", rd, L, best)):
                xs = [x["t448"][k] for x in r]
                m = tuple(med(x[i] for x in xs) for i in (0, 1)) if k == "drift" else med(xs)
                cells.append(f"{T448.fmt(k, m)} ({sum(SC.match(k, x, t) for x in xs)}/5)")
            md.append(f"| {SC.LABEL[k]} | {T448.fmt(k, t)} | " + " | ".join(cells) + " |")
        md += ["", f"Missed at h {best}: " + "; ".join(
            f"seed {560 + i}: {', '.join(x['misses']) or 'none'}" for i, x in enumerate(runs("verdict_runs", rd, L, best)))]
md += ["", "## Verdict", "", f"- Issue #141: **{R['verdict']}**.", f"- Reading 2 (not the issue's rule): {R['checks']['card']['rule']}."]
(out / "t525.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
