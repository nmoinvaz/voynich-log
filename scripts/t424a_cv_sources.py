"""T424a, exploratory (added after seeing T424a): does a strongly syllabic source allow more castling? T424a's panel was European plus
Pliny. Here the same curves and crossing points (A*, B1*; half and edge moves) for languages written in open syllables, which
alternate more and so could take more castling before reaching the Voynich. No verdict; the allowed rate per language is reported.
Usage: t424a_cv_sources.py REPO BIBLES WORK DL OUT.md"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t328_gap_junction import lines  # noqa: E402
from t391_vowel_placement import sukhotin  # noqa: E402
from t424a_castle_placement import FILES, GRID, NW, SEED, SIDE, bible, crossing, features, plant  # noqa: E402

CV = ["Maori", "Swahili-NT", "Shona", "Zulu-NT", "Xhosa", "Tagalog", "Cebuano", "Malagasy", "Indonesian", "Somali"]

if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5])
    vy = {}
    for k, f in FILES.items():
        L = lines(repo / f)
        for lg in "AB": vy[f"{k} {lg}"] = [tuple(w) for l in L if l[0] == lg for w in l[2]]
    vf = {c: features(ws, sukhotin(ws)) for c, ws in vy.items()}
    md = ["## T424a exploratory: syllabic sources\n", "| Language | Words | A* plain | B1* plain | " + " | ".join(f"P {c} half / edge" for c in vy) + " |",
          "|---|---:|---:|---:|" + "---|" * len(vy)]
    for lg in CV:
        ws = bible(bib, lg)[:NW]; curves = {}
        for move in ("half", "edge"):
            rows = []
            for p in GRID:
                cw = plant(ws, p, move, random.Random(f"{SEED}{lg}{move}{p}")); rows.append(features(cw, sukhotin(cw)))
            curves[move] = rows
        P = {(c, mv): min(crossing([r[m] for r in curves[mv]], vf[c][m], m) for m in SIDE) for c in vy for mv in curves}
        md.append(f"| {lg} | {len(ws):,} | {curves['half'][0]['A*']:.3f} | {curves['half'][0]['B1*']:.3f} | " +
                  " | ".join(f"{P[(c, 'half')]:.2f} / {P[(c, 'edge')]:.2f}" for c in vy) + " |")
        print(lg, file=sys.stderr, flush=True)
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
