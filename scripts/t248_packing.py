"""T248: packing of the vocabulary (sorted neighbors one glyph apart) as a new trait, scored on every model.
Usage: t248_packing.py REPO BIBLES WORK DL"""
import json, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t213_model3 import Junction  # noqa: E402
from t215_217_218 import Model4  # noqa: E402
from t231_naibbe_hybrid import Naibbe, one_edit  # noqa: E402
from t241_contest import plain_words, Codebook, units, generate  # noqa: E402

def packing(ws):
    c = Counter(ws); adj = lambda L: sum(one_edit(a, b) for a, b in zip(L, L[1:])) / max(1, len(L) - 1)
    t = list(c); t2 = [w for w in t if c[w] >= 2]
    return adj(sorted(t)), adj(sorted(t, key=lambda w: w[::-1])), adj(sorted(t2))

def flat(T): return [w for pg in T for p in pg for l in p for w in l]

def ok(v, t): return abs(v - t) <= max(.25 * t, .03)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results"
    V = {L: structure(L) for L in "AB"}; W = {L: words(V[L]) for L in "AB"}; N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    la = [tuple(w) for w in vx.bible("Latin")]; tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    nb = [tuple(vx.glyphs(w)) for l in open(repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt") for w in l.split()]
    print("## T248: how tightly is the vocabulary packed?\n\nShare of sorted neighbors one glyph apart (by start; by ending; by start for types used >= 2 times). Band: within 25% of the Voynich value. ✓ = matches.\n")
    res = {}
    for L in "AB":
        n = len(W[L]); tv = packing(W[L]); sk = skeleton(V[L]); r = edge_ratio(V[L])
        odd = [w for i, pg in enumerate(V[L]) if i % 2 for p in pg for l in p for w in l]; even = [w for i, pg in enumerate(V[L]) if not i % 2 for p in pg for l in p for w in l]
        m = min(len(odd), len(even))
        models = {}
        for text, mech in (("German", "W"), ("English", "W"), ("French", "W"), ("Pliny", "W"), ("English shuffled", "W"), ("Latin", "N")):
            cfg = json.loads((rd / f"t241/{text.replace(' ', '_')}__{mech}.json").read_text())["layouts"][L]; ws = plain_words(text, bib, dl); half = len(ws) // 2
            part = ws[:half] if L == "B" else ws[half:]; CB = Codebook(V[L], N, part, cfg["K"]); toks = units(part, CB.code, random.Random(20261218))
            T0, _ = generate(N, CB, toks, sk, 1.0, r, 0, 0, 3, 1); sc = mean_len(flat(T0)) / mean_len(W[L])
            T, _ = generate(N, CB, toks, sk, sc, r, cfg["beta"], cfg["gamma"], cfg["sigma"], 7)
            models[f"{text} {'window hybrid' if mech == 'W' else 'nomenclator'}"] = flat(T)
        models["Model 3 (junction)"] = flat(Junction(V[L], L).generate(2, 9))
        models["Model 4 (Latin, k 1)"] = flat(Model4(V[L], la if L == "A" else la[30000:], 1).generate(3, 27))
        models["Timm"] = tm[:n]; models["Naibbe"] = nb[:n]; models["Latin (reference)"] = la[:n]
        print(f"### Layout {L} ({n:,} tokens)\n\n| Text | By start | By ending | By start, types used >= 2 | Matches |\n|---|---:|---:|---:|---:|")
        print(f"| **Voynich {L}** | **{tv[0]:.1%}** | **{tv[1]:.1%}** | **{tv[2]:.1%}** | - |")
        for nm, ws in ((f"Voynich {L}, odd pages ({m:,} tokens)", odd[:m]), (f"Voynich {L}, even pages ({m:,} tokens)", even[:m])):
            p = packing(ws); print(f"| {nm} | {p[0]:.1%} | {p[1]:.1%} | {p[2]:.1%} | (noise check) |")
        for name, ws in models.items():
            p = packing(ws[:n]); mk = [ok(a, b) for a, b in zip(p, tv)]; res.setdefault(name, []).append(all(mk))
            print(f"| {name} | " + " | ".join(f"{a:.1%} {'✓' if k else '✗'}" for a, k in zip(p, mk)) + f" | {sum(mk)}/3 |", flush=True)
        print()
    passed = [k for k, v in res.items() if all(v) and k != "Latin (reference)"]
    print(f"Models matching all three packing values in both layouts: {', '.join(passed) or 'none'}\n")
