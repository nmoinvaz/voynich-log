"""Write t512.md from the saved runs. Usage: t512_report.py REPO BIBLES WORK DL OUTDIR (OUTDIR = results/t512)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5])
res, E, V = (json.load(open(out / f)) for f in ("t512.json", "explore/explore.json", "explore/strict_verdict.json"))
med = statistics.median
GROUPS = [("registered", res["fit"], "B"), ("strict*", E["strict"], "B"), ("no check*", E["no_check"], "B"),
          ("strict*, seeds 500-504", V, "B"), ("strict*, seeds 500-504", V, "A")]


def cells():
    """(rule, layout, r, runs that wrote a text, runs asked)."""
    for name, data, L in GROUPS:
        by = {}
        for k, x in data.items():
            l, r, _ = k.split("|")
            if l == L: by.setdefault(float(r), []).append(x)
        for r, xs in sorted(by.items()): yield name, L, r, [x for x in xs if "traits" in x], len(xs)


def match(xs, L, k): return sum(SC.match(k, x["traits"][k], res["voynich"][L]["t448"][k]) for x in xs)


md = ["## T512: cipher tables revised quire by quire", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. " +
      "Table sets: " + ", ".join(f"{L} {n}" for L, n in res["quires"].items()) + ".",
      "Rules: **registered** = plan.md. **strict** = no two letters share a spelling in a column on any table. " +
      "**no check** = the scribe writes a word even if it also reads as other letters. * = exploratory, chosen after the registered run.",
      "", "Cells are medians over the seeds that wrote a text.", "",
      "### Drift, near-repeats, misses and reader", "",
      "| Rule | Layout | r | Wrote | Recovered, lowest | Drift rho | Drift matched | Near-repeat | Near matched | T448 missed | Shared entries | Fallback |",
      "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for L in "BA":
    v = res["voynich"][L]["t448"]
    md.append(f"| Voynich | {L} | - | - | - | {v['drift'][0]:+.3f} | - | {v['near']:+.1%} | - | - | - | - |")
for name, L, r, xs, n in cells():
    if not xs:
        md.append(f"| {name} | {L} | {r:g} | 0/{n} | - | - | - | - | - | - | - | - |"); continue
    md.append(f"| {name} | {L} | {r:g} | {len(xs)}/{n} | {min(x['recovered'] for x in xs):.2%} | {med(x['traits']['drift'][0] for x in xs):+.3f} | "
              f"{match(xs, L, 'drift')}/{len(xs)} | {med(x['traits']['near'] for x in xs):+.1%} | {match(xs, L, 'near')}/{len(xs)} | "
              f"{med(len(x['misses']) for x in xs):g} | {med(x['shared_entries'] for x in xs):g} | "
              f"{med(x.get('fallback', 0) / max(x.get('tried', 0), 1) for x in xs):.1%} |")

md += ["", "Shared entries: entries on the last quire's tables whose spelling another letter also has in that column.", "",
       "### Letter pairs with no accepted spelling, registered rule, worst quire (of 529)", "", "| r | 480 | 481 | 482 |", "|---:|---:|---:|---:|"]
S = E["stuck_pairs_registered"]
md += [f"| {r:g} | " + " | ".join(str(S[f"{r}|{i}"]) for i in (480, 481, 482)) + " |" for r in (.01, .05, .2, .7)]

md += ["", "### gates.py and split share", "",
       "| Rule | Layout | r | Tokens | Edge MI excess | Singletons | Split share | H1 chars / glyphs | h2 chars / glyphs |",
       "|---|---|---:|---:|---:|---:|---:|---:|---:|"]


def grow(a, b, r, tokens, g, split):
    return (f"| {a} | {b} | {r} | {tokens:,.0f} | {g['edge']:+.3f} | {g['single']:.1%} | {split:.1%} | "
            f"{g['h1c']:.3f} / {g['h1g']:.3f} | {g['h2c']:.3f} / {g['h2g']:.3f} |")


for L in "BA":
    v = res["voynich"][L]
    md.append(grow("Voynich", L, "-", v["gates"]["tokens"], v["gates"], v["split"]))
for name, L, r, xs, n in cells():
    if not xs: continue
    g = {k: med(x["gates"][k] for x in xs) for k in xs[0]["gates"]}
    md.append(grow(name, L, f"{r:g}", g["tokens"], g, med(x["split"] for x in xs)))

for title, picks in (("B", [("Voynich", None, 0), ("registered", "registered", 0), ("strict*, seeds 500-504", "strict*, seeds 500-504", .05)]),
                     ("A", [("Voynich", None, 0), ("strict*, seeds 500-504", "strict*, seeds 500-504", .05)])):
    cols = [next(c for c in cells() if (c[0], c[1], c[2]) == (rule, title, r)) for _, rule, r in picks[1:]]
    md += ["", f"### T448 traits, layout {title}: median, and seeds matching", "",
           "| Trait | Voynich | " + " | ".join(f"{p[0]}, r {p[2]:g}" for p in picks[1:]) + " |", "|---|" + "---:|" * len(picks)]
    for k in T448.KEYS:
        row = [T448.fmt(k, res["voynich"][title]["t448"][k])]
        for *_, xs, n in cols:
            v = [x["traits"][k] for x in xs]
            m = tuple(med(a[i] for a in v) for i in (0, 1)) if k == "drift" else med(v)
            row.append(f"{T448.fmt(k, m)} ({match(xs, title, k)}/{len(xs)})")
        md.append(f"| {SC.LABEL[k]} | " + " | ".join(row) + " |")

md += ["", "## Verdict", "", f"- Registered rule: **{res['verdict']}**. No r on the grid lets all three fit seeds write; none is eligible.",
       "- A, seeds 500-504 and the choice of r were not run under the registered rule.",
       "- The refutation rests partly on the decodability rule. See the exploratory rows.", "",
       "## Reading", "",
       "- Revising the tables does make drift. Under every rule that can write at r 0.05, B's drift is at or above the Voynich's.",
       "- Copying common spellings puts one spelling on several letters. With the Naibbe word check the scribe then finds no",
       "  unambiguous word for some letter pair from r 0.05 on. Without the check the reader falls below 99% at every r.",
       "- Exploratory: tables kept globally decodable match drift at r 0.05 with the reader above 99.6%. It holds on fresh",
       "  seeds and held-out A (5/5 each, rho +0.37 and +0.32). B misses 5 traits there, against 3 at r 0, and edge MI falls.",
       "- Near-repeats stay negative at every r under every rule, so the favored line is out of reach either way.",
       "- The no-check arm was stopped at r 0.7: the loaded machine gave it no time, and it was already below 99% at r 0.01.",
       "", "Graph: `t512.svg` (`scripts/t512_graph.py`)."]
(out / "t512.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
