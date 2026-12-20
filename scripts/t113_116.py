"""T113 prose sentence edges; T114 thinned chant on compare8; T115 final-glyph runs; T116 wrap-seed CIs.
Usage: t113_116.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import compare8 as c8  # noqa: E402
import mx  # noqa: E402
import vx  # noqa: E402
from t101_104 import edge_info  # noqa: E402
from t106_verse import dante, verse_pages  # noqa: E402
from t109_112 import merged, page_lines, prose, punct_text, rhyme, wrap  # noqa: E402

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); c8.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4])
    V = {L: mx.voynich_text(L) for L in "AB"}
    print("## T113: edge info, Voynich lines vs prose sentences\n")
    print("| Text | Units | First-symbol info | Last-symbol info |\n|---|---:|---:|---:|")
    for L in "AB":
        f, l = edge_info(mx.lines(V[L])); print(f"| Voynich {L} lines | {len(mx.lines(V[L])):,} | {f:.1%} | {l:.1%} |")
    for name, fn in (("Herodotus", "herodotus/herodotus.xml"), ("Dioscorides", "dioscorides/dioscorides.xml")):
        pg = punct_text(prose(dl / fn))
        for lab, br in (("sentences", ("sent",)), ("sentences and comma clauses", ("sent", "bar"))):
            ls = mx.lines(pg, br); f, l = edge_info(ls)
            print(f"| {name}, {lab} | {sum(len(x) >= 3 for x in ls):,} | {f:.1%} | {l:.1%} |")

    print("\n## T114: recitation-thinned chant on the 8 measures\n")
    print(c8.header(), end="")
    rows = mx.load()
    for lvl, q in (("word", 0.795), ("neume", 0.633)):
        m, ok = c8.score([list(u) for u in merged(rows, lvl, q)]); print(c8.row(f"Chant {lvl}, q={q}", m, ok))

    print("\n## T115: lines sharing the final glyph with a nearby line\n")
    print("| Text | Lag | Real | Shuffled | Ratio | p |\n|---|---:|---:|---:|---:|---:|")
    sets = {"Dante (check)": page_lines(verse_pages(dante(dl))), "Voynich A": page_lines(V["A"]), "Voynich B": page_lines(V["B"])}
    for n, pl in sets.items():
        for lag in ((1, 2) if n.startswith("Dante") else (1,)):
            r, m, q, p = rhyme(pl, lag, k=1); print(f"| {n} | {lag} | {r:.1%} | {m:.1%} | {q:.2f} | {p:.3f} |")

    print("\n## T116: coupling kept across wrapped-prose line breaks, 20 wrap seeds\n")
    print("| Text | Mean | 10th pct | 90th pct |\n|---|---:|---:|---:|")
    for L in "AB":
        widths = [sum(len(u) for u in l) for l in mx.lines(V[L])]
        vm = sum(len(u) for p in V[L] for _, u in p) / sum(len(p) for p in V[L])
        for name in ("Latin", "Italian"):
            ws = vx.bible(name)[:30000]; lm = sum(map(len, ws)) / len(ws); wd = [max(4, round(w * lm / vm)) for w in widths]
            rs_ = sorted(mx.retention(wrap(ws, wd, seed=s), {"line"}, seed=s)[0] for s in range(20))
            print(f"| {name} on Voynich {L} widths | {sum(rs_) / 20:.0%} | {rs_[2]:.0%} | {rs_[17]:.0%} |", flush=True)
