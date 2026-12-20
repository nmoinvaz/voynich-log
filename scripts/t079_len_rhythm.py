"""T079: lag-1 correlation of word length within lines. Usage: t079_len_rhythm.py REPO BIBLES WORK DL"""
import statistics as stt, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def lagcorr(lines):
    x = [a for l in lines for a, b in zip(l, l[1:])]; y = [b for l in lines for a, b in zip(l, l[1:])]
    return stt.correlation(x, y)

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); R = {}
    for L in "AB": R[f"Voynich {L}"] = lagcorr([[len(vx.glyphs(w)) for w in r["words"]] for r in vx.lines() if r["lang"] == L])
    t = [len(vx.glyphs(w)) for w in vx.timm()]; R["Timm generator"] = lagcorr([t[i:i + 8] for i in range(0, len(t), 8)])
    for n in vx.LANGS5:
        w = [len(x) for x in vx.bible(n)[:30000]]; R[n] = lagcorr([w[i:i + 8] for i in range(0, len(w), 8)])
    print("| Text | Lag-1 word-length correlation |\n|---|---:|")
    for n, v in R.items(): print(f"| {n} | {v:+.3f} |")
    lv = [R[n] for n in vx.LANGS5]; lo, hi = min(lv), max(lv); t = R["Timm generator"]
    for L in "AB":
        v = R[f"Voynich {L}"]; print(f"Voynich {L}: {v:+.3f}; language-like [{lo:+.3f}, {hi:+.3f}]? {lo <= v <= hi}; generator-like (|v - Timm| <= 0.05 and outside)? {abs(v - t) <= 0.05 and not lo <= v <= hi}")
