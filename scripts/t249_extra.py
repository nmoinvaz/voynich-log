"""T249: score the best recreations on traits never checked: layout traits, junction share (T242), edge profile (T238).
Usage: t249_extra.py REPO BIBLES WORK DL"""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len, traits, match, fmt, LABEL, page_lines, shuffled  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t215_217_218 import prevword  # noqa: E402
from t238_reverse import excess  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t241_contest import plain_words, Codebook, units, generate  # noqa: E402

LAYOUT = ["linestart", "firstline", "shorten", "fill"]

def profile(T):
    P = page_lines(T); rnd = random.Random(4); nulls = [shuffled(P, rnd) for _ in range(5)]
    es = excess(P, "ES", "line", nulls)[0]; se = excess(P, "SE", "line", nulls)[0]; return es, se, es / se if se > .002 else float("inf")

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results"
    V = {L: structure(L) for L in "AB"}; N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv"); la = [tuple(w) for w in vx.bible("Latin")]
    print("## T249: the best recreations on traits they were never checked against\n")
    for L in "AB":
        sk = skeleton(V[L]); r = edge_ratio(V[L]); latL = wrap_into(la[30000:], sk, mean_len(la[:20000]) / mean_len(words(V[L]))); lat = prevword(latL)[0]
        texts = {f"Voynich {L}": V[L]}
        for text in ("German", "English"):
            cfg = json.loads((rd / f"t241/{text}__W.json").read_text())["layouts"][L]; ws = plain_words(text, bib, dl); half = len(ws) // 2
            part = ws[:half] if L == "B" else ws[half:]; CB = Codebook(V[L], N, part, 0); toks = units(part, CB.code, random.Random(20261218))
            T0, _ = generate(N, CB, toks, sk, 1.0, r, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V[L]))
            texts[f"{text} window hybrid"] = generate(N, CB, toks, sk, sc, r, cfg["beta"], cfg["gamma"], cfg["sigma"], 7)[0]
        res = {k: (traits(T), prevword(T)[0] / lat, profile(T)) for k, T in texts.items()}; tv = res[f"Voynich {L}"][0]
        print(f"### Layout {L}\n\n| Trait | " + " | ".join(texts) + " |\n|---|" + "---:|" * len(texts))
        for k in LAYOUT:
            print(f"| {LABEL[k]} | " + " | ".join(fmt(k, res[n][0][k]) + ("" if n.startswith("Voynich") else (" ✓" if match(k, res[n][0][k], tv[k]) else " ✗")) for n in texts) + " |")
        print("| Junction: previous word beyond its last glyph, share of Latin's | " + " | ".join(
            f"{res[n][1]:.0%}" + ("" if n.startswith("Voynich") else (" ✓" if res[n][1] <= .5 else " ✗")) for n in texts) + " |")
        print("| Edge profile: end->start / start->end | " + " | ".join(
            f"{res[n][2][0]:+.3f} / {res[n][2][1]:+.3f} ({res[n][2][2]:.0f}x)" + ("" if n.startswith("Voynich") else (" ✓" if res[n][2][2] >= 5 else " ✗")) for n in texts) + " |\n", flush=True)
