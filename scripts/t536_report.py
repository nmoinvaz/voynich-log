"""T536 report: tables from t536.json beside T533's Latin Bible. Usage: t536_report.py RESULTS"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
RES = Path(sys.argv[1])
NEW = json.loads((RES / "t536/t536.json").read_text())
OLD = json.loads((RES / "t533/t533.json").read_text())
V = NEW["voynich"]
KEYS = list(V["B"]["t448"])
LABEL = {"edge": "Edge MI excess", "R": "R (edge / within-word)", "reset": "Line reset", "wordmi": "Word-pair MI excess",
         "near": "Near-repeat excess", "nbr": "Types with a one-edit neighbor", "halves": "Halves MI / entropy",
         "drift": "Vocabulary drift rho", "types": "Types per 10k tokens", "MF": "End lock MF", "CV": "Word-length CV", "Rlast": "R_last"}
TEXTS = [("Latin Bible (T533)", lambda L: [OLD["verdict_runs"][f"{L}|0.4|{s}"] for s in range(600, 605)], range(600, 605))] + [
    (name, lambda L, n=n: [NEW["runs"][f"{n}|{L}|{s}"] for s in range(620, 625)], range(620, 625))
    for n, name in (("italian", "Italian Bible"), ("pliny", "Pliny"), ("pliny20", "Pliny 20 (exploratory)"))]


def fmt(k, v):
    if k == "drift": return f"{v[0]:+.2f}"
    if k in ("types",): return f"{v:,.0f}"
    if k in ("edge", "wordmi", "halves"): return f"{v:+.3f}"
    if k in ("near", "nbr"): return f"{v:+.1%}" if k == "near" else f"{v:.1%}"
    return f"{v:.3f}" if k in ("MF", "CV", "Rlast") else f"{v:.2f}"


def row(x, lead):
    g, s = x["gates"], x.get("slot")
    rec = f"{x['recovered']:.2%}" if "recovered" in x else "-"
    miss = f"{len(x['misses'])}: {', '.join(x['misses']) or 'none'}" if "misses" in x else "-"
    return (f"| {lead} | {x['t448']['drift'][0]:+.3f} ({x['t448']['drift'][1]:.3f}) | {x['near']:+.1%} | {x['split']:.1%} | {g['edge']:+.3f} | "
            f"{g['single']:.1%} | {g['h1c']:.3f} / {g['h1g']:.3f} | {g['h2c']:.3f} / {g['h2g']:.3f} | {g['tokens']:,} | "
            f"{s['tok_R']:.1f} / {s['typ_R']:.1f} | {rec} | {miss} |")


HEAD = ["| Text | Seed | Drift rho (p) | Near-repeat | Split share | Edge MI excess | Singletons | H1 chars / glyphs | h2 chars / glyphs | Tokens "
        "| Slot-regular tok / typ | Reader | T448 missed |", "|---|---:" + "|---:" * 11 + "|"]
md = ["## T536: T533's scribe on other plaintexts", "", "Plan: plan.md. Controls and first 200 letters: controls.md.",
      "Settings as T533 (r .05, h .4); seeds 620-624. Latin Bible rows are T533's seeds 600-604.", "", "### Summary, medians of five seeds", "",
      "| Text | Section | T448 misses | Reader, lowest | Near-repeat | Split share | Edge MI excess | Singletons | h2 chars | Types per 10k | Slot tok / typ |",
      "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
m = statistics.median
for L in "BA":
    v = V[L]
    md.append(f"| Voynich | {L} | - | - | {v['near']:+.1%} | {v['split']:.1%} | {v['gates']['edge']:+.3f} | {v['gates']['single']:.1%} | "
              f"{v['gates']['h2c']:.3f} | {v['t448']['types']:,.0f} | {v['slot']['tok_R']:.1f} / {v['slot']['typ_R']:.1f} |")
    for name, get, _ in TEXTS:
        xs = get(L)
        md.append(f"| {name} | {L} | {m(len(x['misses']) for x in xs):g} ({', '.join(str(len(x['misses'])) for x in xs)}) | "
                  f"{min(x['recovered'] for x in xs):.2%} | {m(x['near'] for x in xs):+.1%} | {m(x['split'] for x in xs):.1%} | "
                  f"{m(x['gates']['edge'] for x in xs):+.3f} | {m(x['gates']['single'] for x in xs):.1%} | {m(x['gates']['h2c'] for x in xs):.3f} | "
                  f"{m(x['t448']['types'] for x in xs):,.0f} | {m(x['slot']['tok_R'] for x in xs):.1f} / {m(x['slot']['typ_R'] for x in xs):.1f} |")
for L in "BA":
    md += ["", f"### Every seed, section {L}", "", *HEAD, row(V[L], "Voynich | -")]
    md += [row(x, f"{name} | {s}") for name, get, seeds in TEXTS for s, x in zip(seeds, get(L))]
for name, get, seeds in TEXTS[1:]:
    for L in "BA":
        xs = get(L)
        md += ["", f"### T448 traits, {name}, section {L}", "", "| Trait | Voynich | " + " | ".join(map(str, seeds)) + " | Matched |", "|---" + "|---:" * 7 + "|"]
        for k in KEYS:
            md.append(f"| {LABEL[k]} | {fmt(k, V[L]['t448'][k])} | "
                      + " | ".join(fmt(k, x["t448"][k]) + (" *" if k in x["misses"] else "") for x in xs)
                      + f" | {sum(k not in x['misses'] for x in xs)}/5 |")
        md += ["", "\\* = missed."]
md += ["", "## Verdict", "",
       *(f"- {name}: median misses B {NEW['median_misses'][n]['B']:g} (bar 2), A {NEW['median_misses'][n]['A']:g} (bar 3)"
         + (" (exploratory)" if n == "pliny20" else "") for n, name in (("italian", "Italian Bible"), ("pliny", "Pliny"), ("pliny20", "Pliny 20"))),
       "- Herbal/medical text: untestable (Regimen too short, Dioscorides is Greek).",
       f"- Verdict: **{NEW['verdict']}**", "", "Graph: `t536.svg` (`scripts/t536_graph.py`)."]
(RES / "t536/t536.md").write_text("\n".join(md) + "\n")
print("\n".join(md[:30]))
