"""T219: which part of a word carries the word-to-word links? Stem-pair MI ratios for several strippings.
Usage: t219_core.py REPO BIBLES WORK DL"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len  # noqa: E402
from t213_model3 import Junction  # noqa: E402
from t215_217_218 import pairs_in_lines  # noqa: E402

CUTS = {"first off": lambda w: w[1:], "last off": lambda w: w[:-1], "both off": lambda w: w[1:-1], "first two off": lambda w: w[2:]}

def ratios(T, seed=2, n=4000, draws=10):
    wi = pairs_in_lines(T); n = min(n, len(wi)); rnd = random.Random(seed); base = 0; acc = dict.fromkeys(CUTS, 0)
    for _ in range(draws):
        s = rnd.sample(wi, n); base += mx.pair_excess(s)
        for k, f in CUTS.items(): acc[k] += mx.pair_excess([(f(a) or ("-",), f(b) or ("-",)) for a, b in s])
    return base / draws, {k: v / base for k, v in acc.items()}

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); V = {L: structure(L) for L in "AB"}
    la = [tuple(w) for w in vx.bible("Latin")]; latB = wrap_into(la, skeleton(V["B"]), mean_len(la[:20000]) / mean_len(words(V["B"])))
    m3 = Junction(V["B"], "B").generate(2, 9); tmA = wrap_into([tuple(vx.glyphs(w)) for w in vx.timm()], skeleton(V["A"]), 1.0)
    print("## T219: which part of a word carries the links?\n\nRatio = MI excess of the cut-down word pairs / MI excess of the whole word pairs.\n")
    print("| Text | Whole words | " + " | ".join(CUTS) + " |\n|---|---:|" + "---:|" * len(CUTS))
    for name, T in [("Latin (reference)", latB), ("Model 3 (first glyph is the junction)", m3), ("Timm generator", tmA), ("Voynich A", V["A"]), ("Voynich B", V["B"])]:
        b, r = ratios(T); print(f"| {name} | {b:+.3f} | " + " | ".join(f"{r[k]:.2f}" for k in CUTS) + " |")
    print()

def ratios_no_repeats(T, **kw):
    from anomaly_map import one_off
    keep = [(a, b) for a, b in pairs_in_lines(T) if a != b and not one_off(a, b)]
    flat = [[[[a, b]]] for a, b in keep]
    return ratios(flat, **kw)

if __name__ == "__main__":
    print("## T219 check: the same with near-copy pairs (equal or one glyph apart) removed\n")
    print("| Text | Whole words | " + " | ".join(CUTS) + " |\n|---|---:|" + "---:|" * len(CUTS))
    for name, T in [("Latin (reference)", latB), ("Model 3", m3), ("Timm generator", tmA), ("Voynich A", V["A"]), ("Voynich B", V["B"])]:
        b, r = ratios_no_repeats(T); print(f"| {name} | {b:+.3f} | " + " | ".join(f"{r[k]:.2f}" for k in CUTS) + " |")
    print()
