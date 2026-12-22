"""Write t543.md from t543.json. Usage: t543_report.py REPO BIBLES WORK DL OUTDIR (results/t543)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.loads((out / "t543.json").read_text())
T533 = json.loads((out.parent / "t533/t533.json").read_text())
NAMES = {"italian": "Italian Bible", "pliny20": "Pliny from book 20"}
SEEDS, med = range(650, 655), statistics.median
V, runs = R["voynich"], R["runs"]
get = lambda n, L: [runs[f"{n}|{L}|{s}"] for s in SEEDS]
latin = lambda L: [T533["verdict_runs"][f"{L}|0.4|{s}"] for s in range(600, 605)]


def cells(x, recovered=True):
    g, s, d = x["gates"], x["slot"], x["t448"]["drift"]
    return (f"{d[0]:+.3f} ({d[1]:.3f}) | {x['near']:+.1%} | {x['split']:.1%} | {g['edge']:+.3f} | {g['single']:.1%} | "
            f"{g['h1c']:.3f} / {g['h1g']:.3f} | {g['h2c']:.3f} / {g['h2g']:.3f} | {g['tokens']:,} | {s['tok_R']:.1f} / {s['typ_R']:.1f}")


md = ["## T543: T533's scribe on Italian and on Pliny's herbal books, each with its own reader model", "",
      "Plan: plan.md (registered before any run). Controls: controls.md. All T533 settings fixed. Seeds 650-654.", "",
      "### Median T448 misses of 12", "", "| Plaintext | B | A |", "|---|---:|---:|",
      f"| Latin Bible (T533, seeds 600-604) | {T533['median_misses']['B']:g} | {T533['median_misses']['A']:g} |",
      *(f"| {NAMES[n]} | {R['median_misses'][n]['B']:g} | {R['median_misses'][n]['A']:g} |" for n in NAMES), "",
      "Favored needs B <= 2 and A <= 3 on both new plaintexts; refuted needs B >= 5 on either.", "",
      f"Verdict: **{R['verdict']}**", ""]
for L in "BA":
    md += [f"### Gates, split, slots, reader: section {L}", "",
           "| Text | Seed | Drift rho (p) | Near-repeat | Split share | Edge MI excess | Singletons | H1 chars / glyphs | h2 chars / glyphs | Tokens | Slot-regular tok / typ | Reader | T448 missed |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
           f"| Voynich | - | {cells(V[L])} | - | - |"]
    for n in NAMES:
        md += [f"| {NAMES[n]} | {s} | {cells(x)} | {x['recovered']:.2%} | {len(x['misses'])}: {', '.join(x['misses']) or 'none'} |"
               for s, x in zip(SEEDS, get(n, L))]
    md.append("")
for n in NAMES:
    for L in "BA":
        md += [f"### T448 traits: {NAMES[n]}, section {L}", "",
               "| Trait | Voynich | " + " | ".join(map(str, SEEDS)) + " | Matched |", "|---|" + "---:|" * 7]
        for k in T448.KEYS:
            md.append(f"| {SC.LABEL[k]} | {T448.fmt(k, V[L]['t448'][k])} | " + " | ".join(
                T448.fmt(k, x["t448"][k]) + (" *" if k in x["misses"] else "") for x in get(n, L))
                + f" | {sum(k not in x['misses'] for x in get(n, L))}/5 |")
        md += ["", "\\* = missed.", ""]
md += ["## Reading", "",
       "Written after seeing the results. It changes nothing above.", "",
       "- The fit does not depend on the Latin Bible, by the registered rule. It passes with no margin: A medians are 3 and 3 against a bar of 3, and Pliny's B median is 2 against 2.",
       "- A varies from 1 to 5 misses across seeds on both new plaintexts. One more miss in one middle seed would have made the verdict undecided.",
       "- The same traits fail as on Latin. A near-repeats are missed on all ten seeds (medians +64.0% Italian, +50.8% Pliny, Voynich +24.9%, T533 Latin +45.7%).",
       "- Word types are too many: B missed on 2/5 Italian and 5/5 Pliny seeds, A on 4/5 and 5/5.",
       "- B word-pair MI is too high on all five Italian seeds and three Pliny seeds.",
       "- Split share stays low (B 28.2% and 24.3% against 41.2%; A 11.4% and 9.8% against 33.2%).",
       "- h2 stays high and A's slot-regular type share (58.3%, 59.1%) stays above the Voynich's 50.4%.",
       "- The Pliny reader model has 343,835 words against about 40,000 for the others, so reader accuracy is not comparable across plaintexts. It does not touch the texts or their traits.",
       "- Books 1-19 include book 1's contents lists, which name book 20's topics.",
       "- Limits: two new plaintexts in two languages, and the scribe is still given the manuscript's quire boundaries.", ""]
md += ["The first run stopped at scoring: T536's scoring code, never reached before, forks its workers before the Voynich",
       "reference values exist. The T543 script starts a new pool before scoring; the rerun used the same seeds and settings.", ""]
md += ["Saved texts: seed 650 of each plaintext and section. Graph: `t543.svg` (`scripts/t543_graph.py`)."]
(out / "t543.md").write_text("\n".join(md) + "\n"); print("\n".join(md[:14]))

print("\nsummary: section | text | drift | near | split | tok_R | typ_R | edge | single | h2c | types/10k | misses by trait")
for L in "BA":
    for name, xs in [("Voynich", [V[L]]), ("Latin", latin(L)), *((NAMES[n], get(n, L)) for n in NAMES)]:
        m = lambda f: med(f(x) for x in xs)
        miss = {k: sum(k in x.get("misses", ()) for x in xs) for k in T448.KEYS}
        print(L, name, f"{m(lambda x: x['t448']['drift'][0]):+.2f}", f"{m(lambda x: x['near']):+.1%}", f"{m(lambda x: x['split']):.1%}",
              f"{m(lambda x: x['slot']['tok_R']):.1f}", f"{m(lambda x: x['slot']['typ_R']):.1f}", f"{m(lambda x: x['gates']['edge']):+.3f}",
              f"{m(lambda x: x['gates']['single']):.1%}", f"{m(lambda x: x['gates']['h2c']):.3f}", f"{m(lambda x: x['t448']['types']):.0f}",
              {k: v for k, v in miss.items() if v}, sep=" | ")
