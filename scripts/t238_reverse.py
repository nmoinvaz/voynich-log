"""T238: is every other word reversed? Edge links by pair parity, with reversed-Latin controls.
Usage: t238_reverse.py REPO BIBLES WORK DL"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len, mi, page_lines, shuffled  # noqa: E402

REL = {"ES": (lambda a: a[-1], lambda b: b[0]), "SE": (lambda a: a[0], lambda b: b[-1]),
       "EE": (lambda a: a[-1], lambda b: b[-1]), "SS": (lambda a: a[0], lambda b: b[0])}

def pairs(P, mode, offs=None):
    """(a, b, parity) for adjacent words in a line; parity from the line start or the page start."""
    out = []
    for pi, pg in enumerate(P):
        g = 0
        for li, ln in enumerate(pg):
            for i in range(len(ln) - 1):
                k = i if mode == "line" else g + i
                o = offs[(pi, li)] if (offs and mode == "line") else (offs[pi] if offs else 0)
                out.append((ln[i], ln[i + 1], (k + o) % 2))
            g += len(ln)
    return out

def excess(P, rel, mode, nulls, offs=None):
    f, h = REL[rel]; res = []
    for par in (0, 1):
        real = mi([(f(a), h(b)) for a, b, p in pairs(P, mode, offs) if p == par])
        base = sum(mi([(f(a), h(b)) for a, b, p in pairs(S, mode, offs) if p == par]) for S in nulls) / len(nulls)
        res.append(real - base)
    allr = mi([(f(a), h(b)) for a, b, _ in pairs(P, mode)]) - sum(mi([(f(a), h(b)) for a, b, _ in pairs(S, mode)]) for S in nulls) / len(nulls)
    return allr, res[0] - res[1]

def analyse(T, reps=200, seed=4):
    P = page_lines(T); rnd = random.Random(seed); nulls = [shuffled(P, rnd) for _ in range(20)]; out = {}
    for mode in ("line", "page"):
        for rel in ("ES", "SE"):
            allr, d = excess(P, rel, mode, nulls)
            hits = 0
            for _ in range(reps):
                offs = {(pi, li): rnd.randrange(2) for pi, pg in enumerate(P) for li in range(len(pg))} if mode == "line" else {pi: rnd.randrange(2) for pi in range(len(P))}
                hits += abs(excess(P, rel, mode, nulls[:2], offs)[1]) >= abs(d)
            out[(mode, rel)] = (allr, d, (1 + hits) / (reps + 1))
    f, h = REL["EE"]; out["EE"] = excess(P, "EE", "line", nulls)[0]; out["SS"] = excess(P, "SS", "line", nulls)[0]
    return out

def reverse_alt(T, run_on):
    out = []
    for pg in T:
        npg, g = [], 0
        for para in pg:
            npara = []
            for ln in para:
                npara.append([w[::-1] if ((g + i) if run_on else i) % 2 else w for i, w in enumerate(ln)]); g += len(ln)
            npg.append(npara)
        out.append(npg)
    return out

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); V = {L: structure(L) for L in "AB"}
    la = [tuple(w) for w in vx.bible("Latin")]; skB = skeleton(V["B"]); latB = wrap_into(la[30000:], skB, mean_len(la[:20000]) / mean_len(words(V["B"])))
    ws = {L: words(V[L]) for L in "AB"}
    print("## T238: is every other word reversed?\n")
    for L in "AB":
        q = [w for w in ws[L] if "q" in w]; qs = sum(w[0] == "q" for w in q) / len(q); qe = sum(w[-1] == "q" for w in q) / len(q)
        print(f"- Voynich {L}: words containing q: {len(q):,}; q first {qs:.1%}, q last {qe:.1%}")
    print("\n| Text | ES excess (all) | SE excess (all) | EE excess | SS excess | D_ES by line (p) | D_SE by line (p) | D_ES by page (p) | D_SE by page (p) |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    cases = [("Control: Latin, plain", latB), ("Control: Latin, every other word reversed (restarts each line)", reverse_alt(latB, False)),
             ("Control: Latin, every other word reversed (runs on across lines)", reverse_alt(latB, True)), ("Voynich A", V["A"]), ("Voynich B", V["B"])]
    for name, T in cases:
        r = analyse(T)
        c = lambda k: f"{r[k][1]:+.3f} ({r[k][2]:.3f})"
        print(f"| {name} | {r[('line', 'ES')][0]:+.3f} | {r[('line', 'SE')][0]:+.3f} | {r['EE']:+.3f} | {r['SS']:+.3f} | "
              f"{c(('line', 'ES'))} | {c(('line', 'SE'))} | {c(('page', 'ES'))} | {c(('page', 'SE'))} |", flush=True)
    print()
