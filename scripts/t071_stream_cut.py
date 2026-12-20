"""T071: R = edge MI excess / within-word adjacent-glyph MI; random re-cut Latin as positive control.
Usage: t071_stream_cut.py REPO BIBLES WORK DL"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t045_separators import coupling, mi  # noqa: E402

def within(pgs, unit):
    return mi([(x, y) for p in pgs for w in p for x, y in zip(unit(w), unit(w)[1:])])

def recut(words, seed):
    s = "".join(words); rnd = random.Random(seed); out, i = [], 0
    lens = [len(w) for w in words]
    while i < len(s):
        k = rnd.choice(lens); out.append(s[i:i + k]); i += k
    return out

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    texts = {"Voynich A": (vx.voynich_pages("A"), vx.glyphs), "Voynich B": (vx.voynich_pages("B"), vx.glyphs),
             "Timm generator": (vx.pages(vx.timm()), vx.glyphs)}
    for n in vx.LANGS5: texts[n] = (vx.pages(vx.bible(n)[:30000]), list)
    texts["Latin re-cut at random (control)"] = (vx.pages(recut(vx.bible("Latin")[:30000], 1)), list)
    print("| Text | Edge MI excess | Within-word glyph MI | R |\n|---|---:|---:|---:|"); R = {}
    for n, (pgs, u) in texts.items():
        _, e = coupling(pgs, u); w = within(pgs, u); R[n] = e / w; print(f"| {n} | {e:+.3f} | {w:.3f} | {R[n]:.2f} |")
    c = R["Latin re-cut at random (control)"]; lmax = max(R[n] for n in vx.LANGS5)
    for L in "AB":
        r = R[f"Voynich {L}"]
        print(f"Voynich {L}: R {r:.2f}; stream-cut (>= {0.8 * c:.2f})? {r >= 0.8 * c}; word-like (<= {lmax:.2f})? {r <= lmax}")
