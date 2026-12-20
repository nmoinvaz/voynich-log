"""Reverse soggetto cavato: is the Voynich a melody made from a Latin text's vowels (Guido's method)?
Then each glyph belongs to one vowel class and the class sequence follows Latin vowel statistics.
Solver: chant_key.Problem with 5 vowel classes as target (Vulgate vowel trigrams).
Rule fixed before running: positive control (Macer set to music by Guido's method, notes hidden as
symbols) must recover >= 80% of vowels; the Voynich fits only if its best score beats Timm, a
Markov-2 surrogate of itself (3 seeds, best) and real chant melodies. Usage: soggetto.py REPO BIBLES WORK DL"""
import random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import chant_key as ck, chant_match as cm, datatypes_screen as ds, repeat_screen as rs  # noqa: E401,E402

ck.PITCH = "aeiou"

def vowels(text):
    return [c for c in text.lower().replace("y", "i").replace("j", "i").replace("v", "u") if c in "aeiou"]

def guido(vs):
    """Each vowel sung on the nearest scale degree carrying it (degrees from G2, vowels repeat every 5)."""
    deg, out = 14, []
    for v in vs:
        opts = [d for d in range(0, 23) if "aeiou"[d % 5] == v]
        deg = min(opts, key=lambda d: (abs(d - deg), d)); out.append(f"n{deg}")
    return out

def markov2(lines, seed):
    nxt = defaultdict(Counter)
    for x in lines:
        x = ["^", "^"] + x
        for i in range(2, len(x)): nxt[tuple(x[i - 2:i])][x[i]] += 1
    r = random.Random(seed); out = []
    for x in lines:
        y = ["^", "^"]
        while len(y) - 2 < len(x):
            c = nxt.get(tuple(y[-2:]))
            if not c: break
            y.append(r.choices(list(c), list(c.values()))[0])
        out.append(y[2:])
    return out

if __name__ == "__main__":
    repo = Path(sys.argv[1]); ds.DL = Path(sys.argv[4])
    vul = [vowels(w) for w in rs.bible_words(rs.BIBLES / "Latin.xml")]
    L, u = ck.model(["".join(v) for v in [sum(vul[i:i + 12], []) for i in range(0, len(vul), 12)] if v])
    mac = [r.split("\t")[-1] for r in open(repo / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8").read().splitlines()[1:]]
    truth = [vowels(t) for t in mac]; notes = [guido(v) for v in truth]
    pr = ck.Problem([n for n in notes if len(n) >= 3], L, u); best, fit, f, _ = pr.solve()
    keep = [(n, v) for n, v in zip(notes, truth) if len(n) >= 3]
    dec = [ck.PITCH[f[pr.syms.index(s)]] for n, _ in keep for s in n]; tru = [c for _, v in keep for c in v]
    acc = sum(a == b for a, b in zip(dec, tru)) / len(tru)
    print(f"positive control (Macer set by Guido's method): {acc:.0%} of vowels recovered, score {best:.3f} -> {'PASS' if acc >= 0.8 else 'FAIL'}")
    if acc < 0.8: sys.exit()
    lang = {}
    for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]
    vb = [[g for w in ws for g in w] for loc, ws in cm.voynich_lines(repo / "voynich_20261028/data/ZL3b-n.txt") if lang.get(loc.split(".")[0]) == "B"]
    timm = [[g for g in l.replace(" ", "").strip()] for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#")]
    chant = [list(m) for m, _ in cm.chant_melodies(ds.chants())][:700]
    rows = [("Voynich B", vb), ("Timm generator", [t for t in timm if len(t) >= 3]), ("Real chant melodies", chant)]
    rows += [(f"Voynich B surrogate (seed {s})", markov2(vb, s)) for s in range(3)]
    print("| Text | Symbols | Best score (higher = more like Latin vowels) |\n|---|---:|---:|")
    res = {}
    for name, lines in rows:
        p = ck.Problem([x for x in lines if len(x) >= 3], L, u); res[name] = p.solve()[0]
        print(f"| {name} | {int(p.uni.sum()):,} | {res[name]:.3f} |", flush=True)
    print(f"| Macer through Guido (control) | | {best:.3f} |")
    nulls = max(v for k, v in res.items() if k != "Voynich B")
    print(f"verdict: {'fits' if res['Voynich B'] > nulls else 'does not fit'} (Voynich {res['Voynich B']:.3f}, best null {nulls:.3f})")
