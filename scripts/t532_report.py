"""Tables of T532 from t532.json, with reading.md appended. Usage: t532_report.py REPO BIBLES WORK DL OUTDIR (results/t532)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t532.json"))
V, med, SEEDS = R["voynich"], statistics.median, range(480, 483)
CELLS = [(1, 0)] + [(k, h) for k in (2, 3) for h in (0, .25, .5) if k in R["k filled"]]


def runs(k, h, L): return [R["runs"].get(f"{k}|{h}|{L}|{i}") for i in SEEDS]


B = R["budget"]
md = ["## T532: several spellings per letter, chosen by habit", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. Seeds 480-482, medians.",
      "Plan: `plan.md`. Controls: `controls.md`. Spellings: `tables.csv`.", "",
      "### Code budget", "", f"The archive's codes use {B['glyphs']} glyphs.", "",
      "| Glyphs | Archive codes | Distinct strings they use | All strings of that length |", "|---:|---:|---:|---:|",
      *(f"| {n} | {r['codes']} | {r['distinct strings used']} | {r['all']:,} |" for n, r in B["by length"].items()), "",
      "Strings each grammar allows (used ones included). Table grammar: smallest and largest of the six tables.", "",
      "| Role | Glyphs | Codes | Role grammar | Table grammar |", "|---|---:|---:|---:|---:|",
      *(f"| {r['role']} | {r['length']} | {r['codes']} | {r['role grammar']:,} | {r['table grammar'][0]}-{r['table grammar'][1]} |" for r in B["rows"]),
      "", "What the draw took, of 414 new spellings at each step:", "",
      "| Spelling | Table grammar | Role grammar | Archive grammar | Same length | Longer |", "|---|---:|---:|---:|---:|---:|",
      *(f"| {name} | " + " | ".join(str(R["draw"][j].get(x, 0)) for x in ("table grammar", "role grammar", "archive grammar", "same length", "longer")) + " |"
        for j, name in (("2", "second"), ("3", "third")))]
for L in "BA":
    v = V[L]
    md += ["", f"### Layout {L}", "",
           "| k | h | Reader, lowest | Near-repeat excess | Edge MI excess | Singletons | H1 chars / glyphs | h2 chars / glyphs | Split share | Slot-regular tok / typ | Glyphs per word | T448 missed |",
           "|---:|---:" + "|---:" * 10 + "|",
           f"| Voynich | - | - | {v['near']:+.1%} | {v['gates']['edge']:+.3f} | {v['gates']['single']:.1%} | {v['gates']['h1c']:.3f} / {v['gates']['h1g']:.3f} | "
           f"{v['gates']['h2c']:.3f} / {v['gates']['h2g']:.3f} | {v['split']:.1%} | {v['slot']['tok_R']:.1f} / {v['slot']['typ_R']:.1f} | {v['glyphs']:.2f} | - |"]
    for k, h in CELLS:
        low = min(R["reader"][f"{k}|{h}|{L}|{i}"] for i in SEEDS); r = runs(k, h, L)
        if None in r: md.append(f"| {k} | {h} | {low:.2%} | not scored |" + " |" * 8); continue
        m = lambda f: med(map(f, r))
        g = lambda x: m(lambda s: s["gates"][x])
        md.append(f"| {k} | {h} | {low:.2%} | {m(lambda s: s['near']):+.1%} | {g('edge'):+.3f} | {g('single'):.1%} | {g('h1c'):.3f} / {g('h1g'):.3f} | "
                  f"{g('h2c'):.3f} / {g('h2g'):.3f} | {m(lambda s: s['split']):.1%} | {m(lambda s: s['slot']['tok_R']):.1f} / {m(lambda s: s['slot']['typ_R']):.1f} | "
                  f"{m(lambda s: s['glyphs']):.2f} | {m(lambda s: len(s['misses'])):g} |")
for L in "BA":
    cells = [(k, h) for k, h in CELLS if None not in runs(k, h, L)]
    md += ["", f"### T448 traits, layout {L}: median, and seeds matching", "",
           "| Trait | Voynich | " + " | ".join(f"k {k}, h {h}" for k, h in cells) + " |", "|---|" + "---:|" * (len(cells) + 1)]
    for t in T448.KEYS:
        want = V[L]["t448"][t]; row = []
        for c in cells:
            xs = [x["t448"][t] for x in runs(*c, L)]
            m = tuple(med(x[i] for x in xs) for i in (0, 1)) if t == "drift" else med(xs)
            row.append(f"{T448.fmt(t, m)} ({sum(SC.match(t, x, want) for x in xs)}/3)")
        md.append(f"| {SC.LABEL[t]} | {T448.fmt(t, want)} | " + " | ".join(row) + " |")
    md += ["", "Missed: " + "; ".join(f"k {k} h {h}: " + " / ".join(", ".join(x["misses"]) or "none" for x in runs(k, h, L)) for k, h in cells)]
md += ["", "## Open leads (median B misses at most 3)", ""]
md += [f"- k {lead.split('|')[0]}, h {lead.split('|')[1]}" for lead in R["leads"]] or ["None."]
if "best" in R: md += ["", f"Saved texts (`<A|B>_seed48N`): k {R['best'].split('|')[0]}, h {R['best'].split('|')[1]}."]
if (out / "reading.md").exists(): md += ["", (out / "reading.md").read_text().rstrip()]
(out / "t532.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
