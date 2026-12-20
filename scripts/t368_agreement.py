"""T368: is the Voynich's ending-to-next-ending link agreement, or copying? Same blind split and table as T362/T367. Adjacent word pairs in
a line that are identical or one edit apart are dropped; the ending-to-ending excess MI of the rest, as a ratio to the within-word excess
MI, is compared with natural text (Latin, Italian, German Bible words poured into the same lines, three offsets) and the T331 generator.
Usage: t368_agreement.py REPO BIBLES WORK DL"""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t362_square as Q  # noqa: E402
import t367_word_profile as W  # noqa: E402
from t311_fresh_message import one_edit  # noqa: E402
from t346_decode import bible_u, clean  # noqa: E402


def ee(units, rnd):
    sp, rows, cols, _, _, _ = Q.symbols(units); rs, cs = set(rows), set(cols)
    cr = lambda p: p if p in rs else "OTHER"; cc = lambda s: s if s in cs else ("EMPTY" if not s else "OTHER"); within, pairs, alln = [], [], 0
    for u in units:
        for l in u["lines"]:
            within += [(cr(sp[w][0]), cc(sp[w][1])) for w in l]
            for a, b in zip(l, l[1:]):
                alln += 1
                if a != b and not one_edit(a, b): pairs.append((cc(sp[a][1]), cc(sp[b][1])))
    wi = Q.excess_mi(within, rnd); return Q.excess_mi(pairs, rnd) / wi, 1 - len(pairs) / alln


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); rnd = random.Random(368)
    md = ["## T368: ending-to-ending link with near-copies removed\n", "| Text | Layout | Pairs dropped (identical or one edit) | R end-end |", "|---|---|---:|---:|"]; verdict = []
    for layout in "AB":
        units = Q.layout_units(repo, layout); v, vd = ee(units, rnd); md.append(f"| Voynich | {layout} | {vd:.1%} | {v:.3f} |"); nat, gen = [], []
        for lang in W.LANGS:
            ws = [x for x in (clean(w) for w in bible_u(bib, lang)) if x]
            for o in W.OFFSETS: r, d = ee(W.pour(units, ws[o:]), rnd); nat.append(r); md.append(f"| {lang} +{o} | {layout} | {d:.1%} | {r:.3f} |")
        for f in sorted((Path(__file__).parent.parent / "results/nulls").glob(f"t331_{layout}*.json")):
            d0 = json.loads(f.read_text()); gu = [dict(page=p["page"], sec="x", lines=[[tuple(w) for w in l if w] for l in p["lines"]]) for p in d0["base"]]
            r, d = ee(gu, rnd); gen.append(r); md.append(f"| T331 generator seed {d0['seed']} | {layout} | {d:.1%} | {r:.3f} |")
        lo, gmax = min(nat), max(gen)
        verdict.append(f"{layout} " + ("agreement-like" if v >= lo / 1.5 and v >= 2 * gmax else "copy-driven" if v < 1.5 * gmax else "undecided")
                       + f" (Voynich {v:.3f}, natural min {lo:.3f}, generator max {gmax:.3f})")
    md += ["", "- Rule, fixed before the run: per layout, agreement-like if the Voynich ratio is >= the natural minimum / 1.5 and >= 2x the generator "
           "maximum; copy-driven if below 1.5x the generator maximum; else undecided.", f"- Verdict: {'; '.join(verdict)}\n"]
    print("\n".join(md))
