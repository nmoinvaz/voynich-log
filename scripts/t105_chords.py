"""T105: tablature chord-order agreement (chord_order.py) on Timm and Naibbe as slot-grammar controls.
Usage: t105_chords.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from chord_order import agreement  # noqa: E402

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    nb = [w for l in open(vx.REPO / "voynich_20261028/controls/generated/naibbe_ciphertext.txt") for w in l.split()]
    texts = {"Voynich A": vx.voynich("A"), "Voynich B": vx.voynich("B"), "Timm generator": vx.timm(),
             "Naibbe ciphertext": nb[:30000]}
    print("| Text | Words | All glyphs agree | Strokes i, e set aside |\n|---|---:|---:|---:|")
    for n, ws in texts.items():
        g = [vx.glyphs(w) for w in ws]
        a1, _ = agreement(g); a2, _ = agreement(g, drop=("i", "e"))
        print(f"| {n} | {len(g):,} | {a1:.0%} | {a2:.0%} |", flush=True)
