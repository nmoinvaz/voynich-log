"""T230: distribution traits of the Naibbe verbose cipher and Timm's self-copying generator vs the Voynich.
Usage: t230_lowent.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len, control_streams  # noqa: E402
from t229_period import dist, dmatch  # noqa: E402

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]); V = {L: structure(L) for L in "AB"}; cs = control_streams(repo)
    dk = ["glyphs", "h1", "h2", "len", "sd"]; DL = {"glyphs": "Glyph types (>= 0.1%)", "h1": "h1 (bits)", "h2": "h2, conditional (bits)", "len": "Mean word length", "sd": "SD of word length"}
    print("## T230: low-entropy period-plausible methods vs the Voynich\n")
    for L in "AB":
        dv = dist(V[L]); rows = {}
        for name in ("Naibbe", "Timm"):
            s = cs[L][name]; rows[name] = dist(wrap_into(s, skeleton(V[L]), mean_len(s[:20000]) / mean_len(words(V[L]))))
        print(f"### Layout {L}\n\n| Trait | Voynich {L} | Naibbe | Timm |\n|---|---:|---:|---:|")
        for k in dk:
            f = (lambda v: f"{v:.0f}") if k == "glyphs" else (lambda v: f"{v:.2f}")
            print(f"| {DL[k]} | {f(dv[k])} | " + " | ".join(f(rows[n][k]) + (" ✓" if dmatch(k, rows[n][k], dv[k]) else " ✗") for n in rows) + " |")
        print("| Distribution traits missed (of 5) | - | " + " | ".join(str(sum(not dmatch(k, rows[n][k], dv[k]) for k in dk)) for n in rows) + " |\n")
