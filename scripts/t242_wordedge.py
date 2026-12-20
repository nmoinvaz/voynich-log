"""T242: is the end->start link of high-edge languages carried by whole words (T217 measure), unlike the Voynich's?
Usage: t242_wordedge.py REPO BIBLES WORK DL"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len  # noqa: E402
from t215_217_218 import prevword  # noqa: E402
from t240_langs import tokens  # noqa: E402

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); bib, work = Path(sys.argv[2]), Path(sys.argv[3]); V = {L: structure(L) for L in "AB"}; skB = skeleton(V["B"]); vB = mean_len(words(V["B"]))
    rows = re.findall(r"^\| \d+ \| (\S+) \| [+-][\d.]+ \| ([+-][\d.]+) \|", (work.parent / "results/t240.md").read_text(), flags=re.M)
    top = [n for n, e in sorted(rows, key=lambda r: -float(r[1]))[:10]]
    res = {}
    for name in ["Latin"] + top:
        ws = tokens(bib / f"{name}.xml"); ws = ws[30000:60000] if len(ws) >= 60000 else ws[:30000]
        res[name] = prevword(wrap_into(ws, skB, mean_len(ws[:20000]) / vB))
    for L in "AB": res[f"Voynich {L}"] = prevword(V[L])
    lx = res["Latin"][0]
    print("## T242: is the end->start link carried by whole words?\n\nExcess = how much the previous whole word predicts the next first glyph beyond its last glyph (T217), within cells of (next stem, previous last glyph).\n")
    print("| Text | Edge excess (T240) | Pairs in cells | Cells | Excess (bits) | p | Share of Latin's |\n|---|---:|---:|---:|---:|---:|---:|")
    edge = dict(rows)
    for name, (ex, p, nc, n) in res.items():
        print(f"| {name} | {edge.get(name, '')} | {n:,} | {nc} | {ex:+.4f} | {p:.3f} | {ex / lx:.0%} |")
    print(f"\nTop-10 languages with share >= 50%: {sum(res[n][0] / lx >= .5 for n in top)} of 10\n")
