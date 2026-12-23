"""Recompute F388's swap shares with the T375 and T376 functions. Usage: t998_f388.py REPO x x DL (vx reads four arguments at import)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t375_final_forms import undo  # noqa: E402
from t376_display_forms import swaps, split  # noqa: E402

for src in ("ZL3b-n", "IT2a-n"):
    L = lines(Path(sys.argv[1]).resolve() / f"voynich_20261028/data/{src}.txt")
    for layout in ("A+B", "A", "B"):
        LL = [l for l in L if layout == "A+B" or l[0] == layout]
        mid = {tuple(w) for l in LL for w in l[2][1:-1]}
        every = [tuple(l[2][-1]) for l in LL if len(l[2][-1]) >= 2 and l[2][-1][-1] == "m"]
        for pop in ("a", "b"):
            out = []
            for x in ("r", "l", "iin", "in", "n", "s", "y"):
                g = tuple(vx.glyphs(x))
                if pop == "a":  # undo swaps in one tuple item, so a multi-glyph partner is one unsplit item there
                    n, keep, _ = undo(LL, "m", "r")
                    words = [tuple(l[2][-1]) for l in LL if not l[5] and len(l[2][-1]) >= 2 and l[2][-1][-1] == "m"]
                else:
                    words, n = every, len(every)
                    keep = sum(w in mid for w in words) / n
                assert len(words) == n
                out.append(f"{x} {sum(w[:-1] + g in mid for w in words) / n:.1%}")
            print(f"{src} {layout} pop {pop}: n {n} written {keep:.1%} | " + ", ".join(out))
    for g in ("p", "f"):
        first, body = split(L); W = [w for w in first if g in w]
        ke = tuple(vx.glyphs("ke" if g == "p" else "te"))
        shares = {x: sum(body[tuple(z for y in w for z in (tuple(vx.glyphs(x)) if y == g else (y,)))] > 0 for w in W) / len(W)
                  for x in ("t", "k", "ke", "te")}
        print(f"{src} first-line {g}: n {swaps(L, g)[0]} | " + ", ".join(f"{x} {s:.1%}" for x, s in shares.items()))
