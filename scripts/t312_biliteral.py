"""T312: Bacon-style biliteral message in paired variant choices (ch/sh, k/t)? B.
Usage: t312_biliteral.py REPO BIBLES WORK DL"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t311_fresh_message as T311  # noqa: E402
from t223_solver3 import pliny  # noqa: E402

G, JIT, NJIT, THRESH = 5, 50, 200, 3.0
POS, NEG = range(21, 26), range(101, 121)
PAIRS = {"ch/sh": (("ch", "sh"), "cs"), "k/t": (("k", "t"), "kt")}
ALPHA = "abcdefghiklmnopqrstuwxyz"  # Bacon's 24 letters (i=j, u=v)
BITS = {c: format(i, "05b") for i, c in enumerate(ALPHA)}


def site(w, pair):
    """Index of the first glyph of the word that carries the pair's bit, or None. ch/sh: first c or s followed by h, not a bench gallows."""
    (a, b), _ = PAIRS[pair]
    if pair == "ch/sh":
        for i in range(len(w) - 1):
            if w[i] in "cs" and w[i + 1] == "h" and not (i + 2 < len(w) and w[i:i + 3] in ("ckh", "cth", "cph", "cfh")): return i
        return None
    for i, g in enumerate(w):
        if g in "kt" and not (i > 0 and w[i - 1] == "c"): return i
    return None


def stream(pages, pair):
    (a, b), _ = PAIRS[pair]; out = []
    for pg in pages:
        for l in pg:
            for w in l:
                i = site(w, pair) if w else None
                if i is not None: out.append(0 if w[i] == a[0] else 1)
    return out


def plant(pages, pair, bits):
    (a, b), _ = PAIRS[pair]; it = iter(bits); out = []
    for pg in pages:
        np_ = []
        for l in pg:
            nl = []
            for w in l:
                i = site(w, pair) if w else None
                if i is not None: w = w[:i] + (a if next(it) == 0 else b)[0] + w[i + 1:]
                nl.append(w)
            np_.append(nl)
        out.append(np_)
    return out


def ent(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())


def dstat(s):
    hs = [ent(collections.Counter(tuple(s[i:i + G]) for i in range(p, len(s) - G + 1, G))) for p in range(G)]
    return statistics.mean(sorted(hs)[1:]) - min(hs)


def jitter(s, r):
    out = []
    for x in s:
        out.append(x)
        if r.random() < 1 / JIT: out.append(r.randrange(2))
    return out


def score(pages, pair, seed):
    s = stream(pages, pair); r = random.Random(seed); d = dstat(s); null = [dstat(jitter(s, r)) for _ in range(NJIT)]
    return dict(z=(d - statistics.mean(null)) / (statistics.stdev(null) or 1e-9), d=d, null=statistics.mean(null), n=len(s), ones=sum(s) / max(1, len(s)))


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); dl = Path(sys.argv[4])
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    F1.retoucher = LOCAL; sys.argv = argv
    import json
    T311.SETTINGS = json.loads(next(l for l in (Path(__file__).parent.parent / "results/t310.md").read_text().splitlines() if l.startswith("Best settings: "))[15:])
    V = F3.B.voynich("ZL", "B"); mep, res, _ = F2.section("B", T311.SETTINGS["reserve"])
    letters = [c for c in "".join(pliny(dl, range(20, 28))) if c in BITS]

    def bits(seed, flip):
        r = random.Random(seed); i = r.randrange(len(letters)); out = []
        while len(out) < 40000:
            out += [int(b) ^ (r.random() < flip) for b in BITS[letters[i % len(letters)]]]; i += 1
        return out

    rows = []
    def run(name, pages, pair, seed):
        s = score(pages, pair, seed); rows.append((name, pair, s)); print(f"<!-- {name} {pair}: z {s['z']:.2f} -->", file=sys.stderr, flush=True); return s
    res_ = {}
    for pair in PAIRS:
        covers = {g: T311.write(F1, mep, res, g) for g in list(POS) + list(NEG)}
        res_[pair] = dict(
            clean=[run(f"planted, seed {g}", plant(covers[g], pair, bits(g, 0.0)), pair, g) for g in POS],
            noisy=[run(f"planted, 10% bits flipped, seed {g}", plant(covers[g], pair, bits(g, 0.1)), pair, g) for g in POS],
            neg=[run(f"no message, seed {g}", covers[g], pair, g) for g in NEG],
            vplant=run("Voynich B with planted message", plant(V, pair, bits(7, 0.1)), pair, 7),
            v=run("Voynich B", V, pair, 7))
    print("## T312: Bacon-style biliteral message in paired variant choices (B)\n")
    print(f"Bit = choice at the first ch/sh (or k/t) site of each word. Statistic: entropy of 5-bit groups, mean of the four other phases minus the lowest phase. "
          f"Null: the same stream with a random bit inserted every ~{JIT} bits (breaks the phase, keeps local habits), {NJIT} times. Vehicle: T310 best settings.\n")
    print("| Text | Pair | Bits | Share 1 | D | Null D | z |\n|---|---|---:|---:|---:|---:|---:|")
    for name, pair, s in rows: print(f"| {name} | {pair} | {s['n']} | {s['ones']:.2f} | {s['d']:.4f} | {s['null']:.4f} | {s['z']:.2f} |")
    det = lambda xs: sum(x["z"] >= THRESH for x in xs); ok = True
    for pair, d in res_.items():
        c = det(d["clean"]) >= 4 and det(d["noisy"]) >= 4 and det(d["neg"]) <= 2 and d["vplant"]["z"] >= THRESH; ok &= c
        print(f"\n- {pair}: planted detected {det(d['clean'])}/5, 10% flipped {det(d['noisy'])}/5, no-message false alarms {det(d['neg'])}/20, "
              f"Voynich with planted message z {d['vplant']['z']:.2f} -> {'pass' if c else 'FAIL'}; Voynich B z {d['v']['z']:.2f}")
    hit = any(d["v"]["z"] >= THRESH for d in res_.values())
    print(f"\n- Verdict: {'control-failed' if not ok else 'supported' if hit else 'refuted'}")
