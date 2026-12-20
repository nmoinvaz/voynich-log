"""T365: fixed formulas at paragraph edges. A recipe opens with Recipe / Accipe / Item, a charm closes with Amen; in any fixed code the
same word then opens (or closes) many paragraphs. Per layout and section with >= 30 paragraphs: share of paragraphs whose first (last)
word is the commonest such word, and the top three together; reference: first and last words of the other lines.
Usage: t365_paragraph_formulas.py REPO BIBLES WORK DL"""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t362_square as Q  # noqa: E402

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); g = lambda w: "".join(w)
    md = ["## T365: fixed formulas at paragraph edges\n", "| Layout | Section | Paragraphs | First word: top (share), top 3 | Last word: top (share), top 3 | Other lines: top first / top last |",
          "|---|---|---:|---|---|---|"]; verdict = []
    for layout in "AB":
        units = Q.layout_units(repo, layout)
        for sec in sorted({u["sec"] for u in units}):
            us = [u for u in units if u["sec"] == sec and any(u["lines"])]
            if len(us) < 30: continue
            first = collections.Counter(next(w for l in u["lines"] for w in l) for u in us)
            last = collections.Counter([w for l in u["lines"] for w in l][-1] for u in us)
            of = collections.Counter(l[0] for u in us for l in u["lines"][1:] if l); ol = collections.Counter(l[-1] for u in us for l in u["lines"][:-1] if l)
            n = len(us); t3 = lambda c: sum(v for _, v in c.most_common(3)) / sum(c.values())
            (fw, fn), (lw, ln) = first.most_common(1)[0], last.most_common(1)[0]
            md.append(f"| {layout} | {sec} | {n} | `{g(fw)}` ({fn / n:.0%}), {t3(first):.0%} | `{g(lw)}` ({ln / n:.0%}), {t3(last):.0%} | "
                      f"`{g(of.most_common(1)[0][0])}` {of.most_common(1)[0][1] / sum(of.values()):.0%} / `{g(ol.most_common(1)[0][0])}` {ol.most_common(1)[0][1] / sum(ol.values()):.0%} |")
            for edge, top, c in (("start", fn / n, first), ("end", ln / n, last)):
                verdict.append(f"{layout}{sec} {edge}: " + ("consistent" if top >= .25 else "refuted" if top < .10 and t3(c) < .20 else "undecided"))
    md += ["", "- Rule, fixed before the run: a fixed formula at a paragraph edge puts one word at >= 25% of that section's paragraph starts (ends); "
           "refuted if the top word is < 10% and the top three < 20%; else undecided.", f"- Verdict: {'; '.join(verdict)}\n"]
    print("\n".join(md))
