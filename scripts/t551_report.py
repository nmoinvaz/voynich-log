"""Write t551.md from t551.json. Usage: t551_report.py REPO BIBLES WORK DL OUTDIR (results/t551)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.loads((out / "t551.json").read_text()); RES = out.parent
NAMES = {"bible": "Latin Bible", "italian": "Italian Bible"}
H, FIT, SEEDS, PLANT, med = R["chosen"], range(480, 483), range(720, 725), range(880, 883), statistics.median
V, runs = R["voynich"], R["runs"]
get = lambda n, h, seeds: [runs[f"{n}|{h}|{s}"] for s in seeds]
old = json.loads((RES / "t545/t545.json").read_text())["runs"]
older = json.loads((RES / "t533/t533.json").read_text())["verdict_runs"]


def cells(x):
    g, d = x["gates"], x["t448"]["drift"]
    return (f"{d[0]:+.3f} ({d[1]:.3f}) | {x['near']:+.1%} | {x['t448']['types']:,.0f} | {x['split']:.1%} | {g['edge']:+.3f} | "
            f"{x['t448']['edge']:+.3f} | {SC.fmt('R', x['t448']['R'])} | {g['single']:.1%} | {g['h1c']:.3f} / {g['h1g']:.3f} | "
            f"{g['h2c']:.3f} / {g['h2g']:.3f} | {g['tokens']:,}")


COLS = ["Drift rho (p)", "Near-repeat", "Types per 10k", "Split share", "Edge MI excess (gates)", "Edge MI excess (T448)", "R",
        "Singletons", "H1 chars / glyphs", "h2 chars / glyphs", "Tokens", "Reader", "T448 missed"]
missed = lambda x: f"{len(x['misses'])}: {', '.join(x['misses']) or 'none'}"
md = ["## T551: give A the same deck as B, then a weaker echo", "",
      "Plan: plan.md (registered before any run). Controls: controls.md. T535's settings: s 2, r .05, f .08, q .50, m .25.", "",
      f"Planted h {R['planted']['h']}: recovered {R['planted']['recovered_h']}.", "",
      "### Fit on A, Latin Bible, seeds 480-482", "",
      "| h | Near-repeat excess, median | Distance from Voynich (+24.9%) | Types per 10k, median | Reader, lowest | T448 missed, median |",
      "|---:|---:|---:|---:|---:|---:|"]
for h, m in R["fit_median_near"].items():
    xs = get("bible", h, FIT)
    md.append(f"| {h} | {m:+.1%} | {m - V['near']:+.1%} | {med(x['t448']['types'] for x in xs):,.0f} | "
              f"{min(x['recovered'] for x in xs):.2%} | {med(len(x['misses']) for x in xs):g} |")
md += ["", f"Chosen h: **{H}**.", "", "### Verdict, seeds 720-724", "",
       "| Plaintext | Median A misses (favored: <= 1, refuted: >= 3) | Seeds with near-repeats in band (favored: >= 3/5, refuted: 0) "
       "| Median near-repeat excess | Median types per 10k | Lowest reader |", "|---|---:|---:|---:|---:|---:|"]
for n in NAMES:
    xs = get(n, H, SEEDS)
    md.append(f"| {NAMES[n]} | {R['median_misses'][n]:g} | {R['near_in_band'][n]}/5 | {med(x['near'] for x in xs):+.1%} | "
              f"{med(x['t448']['types'] for x in xs):,.0f} | {min(x['recovered'] for x in xs):.2%} |")
md += ["", f"Verdict: **{R['verdict']}**", ""]

# A at s 0 (T545; T533 for h .4) beside s 2, same h
s0 = [old[f"bible|{H}|{s}"] for s in FIT] if H < .4 else []
s0v = [old[f"bible|{H}|{s}"] for s in range(670, 675)] if f"bible|{H}|670" in old else [older[f"A|{H}|{s}"] for s in range(600, 605)]
source = "T545, seeds 670-674" if f"bible|{H}|670" in old else "T533, seeds 600-604"
line = lambda xs: (f"near {med(x['near'] for x in xs):+.1%}, types {med(x['t448']['types'] for x in xs):,.0f}, "
                   f"misses {med(len(x['misses']) for x in xs):g}")
md += [f"A at h {H}, Latin Bible, medians: s 0, f .06 ({source}): {line(s0v)}. s 2, f .08 (seeds 720-724): {line(get('bible', H, SEEDS))}. "
       "Descriptive; the run-together rate differs as well as the deck.", ""]
for title, groups in (("verdict texts", [(n, H, SEEDS) for n in NAMES]),
                      ("fit texts", [("bible", float(h), FIT) for h in R["fit_median_near"]])):
    md += [f"### Gates, split, reader: {title}", "", "| Plaintext | h | Seed | " + " | ".join(COLS) + " |",
           "|---|" + "---:|" * (len(COLS) + 1) + "---|", f"| Voynich A | - | - | {cells(V)} | - | - |"]
    for n, h, seeds in groups:
        md += [f"| {NAMES[n]} | {h} | {s} | {cells(x)} | {x['recovered']:.2%} | {missed(x)} |" for s, x in zip(seeds, get(n, h, seeds))]
    md.append("")
for n in NAMES:
    md += [f"### T448 traits: {NAMES[n]}, section A, h {H}", "",
           "| Trait | Voynich | " + " | ".join(map(str, SEEDS)) + " | Matched |", "|---|" + "---:|" * 7]
    for k in T448.KEYS:
        md.append(f"| {SC.LABEL[k]} | {T448.fmt(k, V['t448'][k])} | " + " | ".join(
            T448.fmt(k, x["t448"][k]) + (" *" if k in x["misses"] else "") for x in get(n, H, SEEDS))
            + f" | {sum(k not in x['misses'] for x in get(n, H, SEEDS))}/5 |")
    md += ["", "\\* = missed.", ""]
md += [f"Saved texts: every text, `<plaintext>_A_h<100h>_seed<seed>.lines.jsonl` with its layout. Graph: `t551.svg` (`scripts/t551_graph.py`)."]
md += ["", "## Reading", "", "Written after seeing the results. It changes nothing above.", "",
       "- On B's deck A's word types fall into band on all ten verdict seeds (medians 3,195 and 3,104 against 2,966). Median misses are 2 on both plaintexts, against 4 on the unconcentrated deck (T545).",
       "- Near-repeats depend on the plaintext at the same h. Latin is in band on 4 of 5 seeds (median +20.2%). Italian is in band on none (+33.2%), which refutes the rule. h was fitted on Latin only; a lower h for Italian is untested.",
       "- Neither plaintext reaches the favored bar of one miss.",
       "- Halves MI / entropy is now missed on 9 of 10 verdict seeds (too high). T535's A arm missed it on 4 of 5 (F606).",
       "- Edge MI excess and R, missed on 7 of 10 seeds in T545, are missed on 1 of 10.",
       "- Split share is 16.2% and 18.0% against the Voynich's 33.2%.",
       "- The planted h .25 came back as .2, inside the .1 allowance. Seeds spread widely (at h .4: +25% to +45%), so three fit seeds place h only roughly."]
(out / "t551.md").write_text("\n".join(md) + "\n"); print("\n".join(md[:30]))
for n in NAMES:
    xs = get(n, H, SEEDS)
    print(n, "misses", [len(x["misses"]) for x in xs], {k: c for k in T448.KEYS if (c := sum(k in x["misses"] for x in xs))},
          "near", [f"{x['near']:+.1%}" for x in xs], "split", f"{med(x['split'] for x in xs):.1%}",
          "h2c", f"{med(x['gates']['h2c'] for x in xs):.3f}", "single", f"{med(x['gates']['single'] for x in xs):.1%}")
