"""T314: biliteral message restarted at each page (5-bit phase counted from the page start)? B.
Usage: t314_biliteral_page.py REPO BIBLES WORK DL"""
import collections, json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t311_fresh_message as T311  # noqa: E402
from t312_biliteral import PAIRS, BITS, G, site, ent  # noqa: E402
from t223_solver3 import pliny  # noqa: E402

NROT, THRESH = 200, 3.0
POS, NEG = range(21, 26), range(101, 121)


def streams(pages, pair):
    (a, _), _ = PAIRS[pair]; out = []
    for pg in pages:
        s = []
        for l in pg:
            for w in l:
                i = site(w, pair) if w else None
                if i is not None: s.append(0 if w[i] == a[0] else 1)
        out.append(s)
    return out


def plant(pages, pair, letters, seed, flip):
    """Each page starts a new letter; the plaintext runs on from page to page; a letter cut by the page end is dropped."""
    (a, b), _ = PAIRS[pair]; r = random.Random(seed); i = r.randrange(len(letters)); out = []
    for pg in pages:
        n = sum(1 for l in pg for w in l if w and site(w, pair) is not None); bits = []
        while len(bits) < n:
            bits += [int(x) ^ (r.random() < flip) for x in BITS[letters[i % len(letters)]]]; i += 1
        it = iter(bits); np_ = []
        for l in pg:
            nl = []
            for w in l:
                k = site(w, pair) if w else None
                if k is not None: w = w[:k] + (a if next(it) == 0 else b)[0] + w[k + 1:]
                nl.append(w)
            np_.append(nl)
        out.append(np_)
    return out


def dstat(ss):
    hs = []
    for p in range(G):
        c = collections.Counter(tuple(s[i:i + G]) for s in ss for i in range(p, len(s) - G + 1, G)); hs.append(ent(c))
    return statistics.mean(sorted(hs)[1:]) - min(hs), hs.index(min(hs))


def score(pages, pair, seed):
    ss = streams(pages, pair); r = random.Random(seed); d, ph = dstat(ss); null = []
    for _ in range(NROT):
        rot = []
        for s in ss:
            k = r.randrange(len(s)) if s else 0; rot.append(s[k:] + s[:k])
        null.append(dstat(rot)[0])
    return dict(z=(d - statistics.mean(null)) / (statistics.stdev(null) or 1e-9), d=d, null=statistics.mean(null), phase=ph, n=sum(map(len, ss)), pages=sum(1 for s in ss if s))


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); dl = Path(sys.argv[4])
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    F1.retoucher = LOCAL; sys.argv = argv
    T311.SETTINGS = json.loads(next(l for l in (Path(__file__).parent.parent / "results/t310.md").read_text().splitlines() if l.startswith("Best settings: "))[15:])
    V = F3.B.voynich("ZL", "B"); mep, res, _ = F2.section("B", T311.SETTINGS["reserve"])
    letters = [c for c in "".join(pliny(dl, range(20, 28))) if c in BITS]
    covers = {g: T311.write(F1, mep, res, g) for g in list(POS) + list(NEG)}
    rows = []; out = {}

    def run(name, pages, pair, seed):
        s = score(pages, pair, seed); rows.append((name, pair, s)); print(f"<!-- {name} {pair}: z {s['z']:.2f} -->", file=sys.stderr, flush=True); return s
    for pair in PAIRS:
        out[pair] = dict(
            clean=[run(f"planted, seed {g}", plant(covers[g], pair, letters, g, 0.0), pair, g) for g in POS],
            noisy=[run(f"planted, 10% bits flipped, seed {g}", plant(covers[g], pair, letters, g, 0.1), pair, g) for g in POS],
            neg=[run(f"no message, seed {g}", covers[g], pair, g) for g in NEG],
            vplant=run("Voynich B with planted message", plant(V, pair, letters, 7, 0.1), pair, 7),
            v=run("Voynich B", V, pair, 7))
    print("## T314: biliteral message restarted at each page (B)\n")
    print(f"Bit = choice at the first ch/sh (or k/t) site of each word; 5-bit groups counted from each page's start and pooled over pages. "
          f"D = mean entropy of the four other phases minus the lowest. Null: each page's bits rotated by a random amount, {NROT} times. Vehicle: T310 best settings.\n")
    print("| Text | Pair | Bits | Pages | Lowest phase | D | Null D | z |\n|---|---|---:|---:|---:|---:|---:|---:|")
    for name, pair, s in rows:
        if not name.startswith("no message"): print(f"| {name} | {pair} | {s['n']} | {s['pages']} | {s['phase']} | {s['d']:.4f} | {s['null']:.4f} | {s['z']:.2f} |")
    det = lambda xs: sum(x["z"] >= THRESH for x in xs); ok = True
    for pair, d in out.items():
        c = det(d["clean"]) >= 4 and det(d["noisy"]) >= 4 and det(d["neg"]) <= 2 and d["vplant"]["z"] >= THRESH; ok &= c
        nz = sorted(x["z"] for x in d["neg"])
        print(f"\n- {pair}: planted {det(d['clean'])}/5, 10% flipped {det(d['noisy'])}/5, no-message false alarms {det(d['neg'])}/20 (z {nz[0]:.2f} to {nz[-1]:.2f}), "
              f"planted Voynich z {d['vplant']['z']:.2f} -> {'pass' if c else 'FAIL'}; Voynich B z {d['v']['z']:.2f}")
    hit = any(d["v"]["z"] >= THRESH for d in out.values())
    print(f"\n- Verdict: {'control-failed' if not ok else 'supported' if hit else 'refuted'}")
