"""T152: are the word spaces off by one glyph? Move every space s glyphs and score the resulting words.
Usage: t152_shift.py REPO BIBLES WORK DL"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402

N = 10000  # tokens scored per condition

def shift_line(words, s):
    g = [x for w in words for x in w]; cuts, at = [], 0
    for w in words[:-1]:
        at += len(w); cuts.append(at + s)
    e = [0] + sorted({c for c in cuts if 0 < c < len(g)}) + [len(g)]  # line ends stay put
    return [tuple(g[i:j]) for i, j in zip(e, e[1:])]

def score(pages, s):
    sp = [[shift_line(ln, s) for ln in pg] for pg in pages]
    fl = [[w for ln in pg for w in ln] for pg in sp]
    toks = [w for p in fl for w in p][:N]
    _, ex = mx.coupling(fl); wi = mx.within_mi(fl)
    return len(set(toks)), ex / wi

def latin_pages(name, shift=0, n=40000):
    ws = [tuple(w) for w in vx.bible(name)[:n]]
    lns = [ws[i:i + 8] for i in range(0, len(ws), 8)]
    if shift: lns = [shift_line(ln, shift) for ln in lns]
    return [lns[i:i + 30] for i in range(0, len(lns), 30)]

def voy_pages(L):
    pg, last = [], None
    for r in vx.lines():
        if r["lang"] != L: continue
        if r["page"] != last: pg.append([]); last = r["page"]
        pg[-1].append([tuple(vx.glyphs(w)) for w in r["words"]])
    return pg

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); random.seed(1)
    cases = [("Latin, true spaces", latin_pages("Latin"), 0), ("Latin, spaces moved +1", latin_pages("Latin", 1), -1),
             ("Italian, spaces moved -1", latin_pages("Italian", -1), 1),
             ("Voynich A", voy_pages("A"), None), ("Voynich B", voy_pages("B"), None)]
    S = (-2, -1, 0, 1, 2)
    print("Shift applied to every space (glyphs; + = right). Types = distinct words in the first "
          f"{N:,} tokens (fewer = more reuse). R = edge MI excess / within-word MI (lower = cleaner breaks).\n")
    print("| Text | " + " | ".join(f"types {s:+d}" for s in S) + " | " + " | ".join(f"R {s:+d}" for s in S)
          + " | Best by types | Best by R | Expected |\n|---|" + "---:|" * (2 * len(S) + 3))
    for name, pages, want in cases:
        r = {s: score(pages, s) for s in S}
        bt = min(S, key=lambda s: r[s][0]); br = min(S, key=lambda s: r[s][1])
        print(f"| {name} | " + " | ".join(f"{r[s][0]:,}" for s in S) + " | " + " | ".join(f"{r[s][1]:.2f}" for s in S)
              + f" | {bt:+d} | {br:+d} | {'' if want is None else f'{want:+d}'} |")
