"""E4 (exploratory): post-hoc-insertion side shifts by type-frequency band against edge-matched frequent tokens (30+).
Usage: nulls_freq_bands.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_screen as NS  # noqa: E402
import nulls_hapax_explore as E  # noqa: E402
import nulls_hapax_confirm as C  # noqa: E402

T = NS.T
BANDS = [(1, 1), (2, 2), (3, 4), (5, 9), (10, 29)]

if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); hdr = T.headers(repo); md = []
    for name, rows in (("ZL", T.zl_lines(repo)), ("IT2a", C.lines_from(repo / "voynich_20261028/data/IT2a-n.txt"))):
        for lg in "BA":
            P = T.build(rows, lg, hdr); tc = collections.Counter(w for p in P for l in p["lines"] for w in l); L = E.token_sides(P)
            for lo, hi in BANDS:
                LL = [t for t in L if lo <= tc[t[0]] <= hi or tc[t[0]] >= 30]; r = random.Random(81)
                c = [E.shift(LL, lambda w: lo <= tc[w] <= hi, lambda w, pg: (w[0], w[-1]), s, r) for s in range(3)]
                md.append(f"| {name} | {lg} | {lo}-{hi} | {c[0][2]} | " + " | ".join(f"{z:.1f} ({m:+.3f})" for z, m, _ in c) + " |")
                print(md[-1], file=sys.stderr, flush=True)
    head = ["## E4 (exploratory): insertion-like shifts by type frequency\n", "Each band against tokens of types with 30+ occurrences sharing first and last glyph; z (mean shift, nats per token).\n",
            "| Transcription | Layout | Type count band | Band tokens | Left unlinked | Bridge linked | Right unlinked |", "|---|---|---|---:|---:|---:|---:|"]
    Path(sys.argv[5]).write_text("\n".join(head + md) + "\n")
