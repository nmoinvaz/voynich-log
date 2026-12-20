"""T067: predict space vs no space from 2 glyphs left and 2 right (count model, half train/half test). F1 by text.
Usage: t067_space_pred.py REPO BIBLES WORK DL"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def gaps(lines):
    out = []
    for ln in lines:
        s, b = [], []
        for i, w in enumerate(ln):
            s += w; b += [0] * (len(w) - 1) + ([1] if i < len(ln) - 1 else [])
        for i in range(len(s) - 1):
            out.append((tuple(s[max(0, i - 1):i + 1]), tuple(s[i + 1:i + 3]), b[i]))
    return out

def f1(lines):
    g = gaps(lines); h = len(g) // 2; tr, te = g[:h], g[h:]
    c = Counter(); n = Counter()
    for l, r, y in tr: c[(l, r)] += y; n[(l, r)] += 1
    cl = Counter(); nl = Counter()
    for l, r, y in tr: cl[(l[-1:], r[:1])] += y; nl[(l[-1:], r[:1])] += 1
    tp = fp = fn = 0
    for l, r, y in te:
        k = (l, r); p = c[k] / n[k] if n[k] >= 3 else (cl[(l[-1:], r[:1])] / nl[(l[-1:], r[:1])] if nl[(l[-1:], r[:1])] else 0)
        yh = p >= 0.5; tp += yh and y; fp += yh and not y; fn += (not yh) and y
    return 2 * tp / (2 * tp + fp + fn)

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    texts = {f"Voynich {L}": [[vx.glyphs(w) for w in r["words"]] for r in vx.lines() if r["lang"] == L] for L in "AB"}
    t = [vx.glyphs(w) for w in vx.timm()]; texts["Timm generator"] = [t[i:i + 8] for i in range(0, len(t), 8)]
    for n in vx.LANGS5:
        w = [list(x) for x in vx.bible(n)[:30000]]; texts[n] = [w[i:i + 8] for i in range(0, len(w), 8)]
    print("| Text | Space F1 from 2+2 glyph context |\n|---|---:|"); R = {}
    for n, ln in texts.items(): R[n] = f1(ln); print(f"| {n} | {R[n]:.3f} |")
    lmax = max(R[n] for n in vx.LANGS5)
    for L in "AB": print(f"Voynich {L}: {R[f'Voynich {L}']:.3f}; above every language ({lmax:.3f})? {R[f'Voynich {L}'] > lmax}")
