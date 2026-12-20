"""T329: strip the added margin glyph from line openings; does the word junction then continue across the line break? A and B.
Usage: t329_strip_margin.py REPO BIBLES WORK DL"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t327_oddity_screen2 as S  # noqa: E402

T = S.T
NPERM, THRESH, NEG = 500, 3.0, 5


def vocab(paras): return {w for p in paras for l in p["lines"] for w in l[1:]}


def strip_ok(b, voc): return len(b) >= 2 and b not in voc and b[1:] in voc


def breaks(paras, voc):
    """(id of line i's last word, line i+1 opening, stratum) for openings the rule strips."""
    out = []
    for pi, p in enumerate(paras):
        L = p["lines"]; nl = len(L)
        for li in range(nl - 1):
            b = L[li + 1][0]
            if strip_ok(b, voc): out.append(((pi, li, len(L[li]) - 1), L[li][-1], (pi, li + 1, 0), b, (pi, li + 1 == nl - 1)))
    return out


def score(pairs, cut, seed):
    """pairs: (first id, first word, second id, second word, stratum); cut 1 = stripped first glyph, 0 = whole word."""
    X = [a[-1] for _, a, _, _, _ in pairs]; Y = [b[cut] for _, _, _, b, _ in pairs]; ids = [j for _, _, j, _, _ in pairs]; own = [i for i, _, _, _, _ in pairs]
    g = collections.defaultdict(list)
    for k, (*_, s) in enumerate(pairs): g[s].append(k)
    mi = lambda ys: T.mi(collections.Counter(zip(X, ys))); o = mi(Y); r = random.Random(seed); nul = []
    for _ in range(NPERM):
        perm = list(range(len(Y)))
        for idx in g.values():
            v = idx[:]; r.shuffle(v)
            for k, x in zip(idx, v): perm[k] = x
        for k in range(len(perm)):
            if ids[perm[k]] == own[k]:
                idx = g[pairs[k][4]]; j = r.choice(idx); perm[k], perm[j] = perm[j], perm[k]
        nul.append(mi([Y[perm[k]] for k in range(len(Y))]))
    return dict(n=len(pairs), z=(o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9))


def planted(paras, voc, n, glyphs, seed, scramble):
    """Mid-line word pairs with a margin glyph glued onto the second word; scramble replaces the second word first (no junction)."""
    r = random.Random(seed); cand = []
    for pi, p in enumerate(paras):
        for li, l in enumerate(p["lines"]):
            for k in range(1, len(l) - 1): cand.append((pi, li, k))
    pool = collections.defaultdict(list)
    for pi, li, k in cand: pool[pi].append(paras[pi]["lines"][li][k + 1])
    out = []
    for pi, li, k in r.sample(cand, min(len(cand), 3 * n)):
        a = paras[pi]["lines"][li][k]; b = r.choice(pool[pi]) if scramble else paras[pi]["lines"][li][k + 1]; b2 = (r.choice(glyphs),) + b
        if strip_ok(b2, voc): out.append(((pi, li, k), a, (pi, li, k + 1), b2, (pi,)))
        if len(out) == n: break
    return out


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); rows = T.zl_lines(repo); hdr = T.headers(repo)
    print("## T329: does the junction continue under the line-start glyph?\n")
    print(f"Rule: a line opening (lines after a paragraph's first) loses its first glyph when the whole word never occurs away from a line start in its "
          f"language and the remainder does. Statistic: MI between the last glyph of line i and the first glyph of line i+1's stripped opening. "
          f"Null: openings permuted within paragraph and last-line flag, no self pairs, {NPERM} times. Positive: mid-line word pairs with a stripped-type "
          f"glyph glued onto the second word. Negatives: the second word replaced by a random word of its paragraph first ({NEG} seeds).\n")
    print("| Text | Lang | Pairs | z stripped | z whole word |\n|---|---|---:|---:|---:|")
    res = {}
    for lang in "AB":
        P = T.build(rows, lang, hdr); voc = vocab(P); br = breaks(P, voc); n_open = sum(len(p["lines"]) - 1 for p in P)
        glyphs = [b[0] for *_, b, _ in br]
        pos = planted(P, voc, len(br), glyphs, 11, False); res[("pos", lang)] = score(pos, 1, 3)["z"]
        print(f"| planted (junction under a glued glyph) | {lang} | {len(pos)} | {res[('pos', lang)]:.2f} | {score(pos, 0, 3)['z']:.2f} |", flush=True)
        for s in range(NEG):
            ng = planted(P, voc, len(br), glyphs, 20 + s, True); res[("neg", lang, s)] = score(ng, 1, 3)["z"]
            print(f"| negative, seed {s + 1} | {lang} | {len(ng)} | {res[('neg', lang, s)]:.2f} | - |", flush=True)
        v = score(br, 1, 5); w = score(br, 0, 5); res[("v", lang)] = v["z"]
        print(f"| Voynich | {lang} | {v['n']} of {n_open} openings | {v['z']:.2f} | {w['z']:.2f} |", flush=True)
        print(f"<!-- {lang} stripped glyphs: {collections.Counter(glyphs).most_common(8)} -->")
    ok = all(res[("pos", l)] >= THRESH for l in "AB") and sum(res[k] >= THRESH for k in res if k[0] == "neg") <= 1
    c = (res[("v", "A")] + res[("v", "B")]) / math.sqrt(2)
    print(f"\n- Controls: planted A {res[('pos', 'A')]:.2f}, B {res[('pos', 'B')]:.2f}; negatives >= {THRESH}: {sum(res[k] >= THRESH for k in res if k[0] == 'neg')}/10 -> {'pass' if ok else 'FAIL'}")
    print(f"- Voynich stripped, combined z {c:.2f}")
    print(f"- Verdict: {'control-failed' if not ok else 'supported' if c >= THRESH else 'refuted'}")
