"""T231: Naibbe tables with homophone choice by junction flow and recency (a scribe's habit), vs the Voynich.
Usage: t231_naibbe_hybrid.py REPO BIBLES WORK DL"""
import csv, random, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import CORE, structure, skeleton, words, mean_len, traits, match, fmt, LABEL  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t215_217_218 import quick  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t229_period import dist, dmatch  # noqa: E402

CARDS = {"alpha": 20, "beta1": 8, "beta2": 8, "beta3": 8, "gamma1": 4, "gamma2": 4}

def clean(text):
    t = "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")
    t = "".join({"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}.get(c, c) for c in t.lower())
    return "".join(c for c in t if c.isalpha()).replace("w", "uu").replace("j", "i").replace("k", "c")

def one_edit(a, b):
    if a == b: return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1: return False
    if la == lb: return sum(x != y for x, y in zip(a, b)) == 1
    if la > lb: a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]: i += 1
    return a[i:] == b[i + 1:]

class Naibbe:
    def __init__(self, table_csv):
        rows = list(csv.DictReader(open(table_csv, encoding="utf-8-sig"))); self.g = {}
        for r in rows:
            s, t, l = r["code"].split("_"); self.g[(s, t, l)] = tuple(vx.glyphs(r["glyphs"]))
        self.uni = {self.g[k] for k in self.g if k[0] == "unigram"}; cat = {}
        for (s1, t1, a), p in self.g.items():
            if s1 != "prefix": continue
            for (s2, t2, b), q in self.g.items():
                if s2 == "suffix": cat.setdefault(p + q, set()).add((a, b))
        self.cat = cat; self.dec_u = {self.g[k]: k[2] for k in self.g if k[0] == "unigram"}
        self.cands = {}

    def options(self, tok):
        if tok in self.cands: return self.cands[tok]
        if len(tok) == 1: out = [(self.g[("unigram", t, tok)], CARDS[t]) for t in CARDS]
        else:
            out = []
            for t1 in CARDS:
                for t2 in CARDS:
                    w = self.g[("prefix", t1, tok[0])] + self.g[("suffix", t2, tok[1])]
                    if w not in self.uni and self.cat[w] == {(tok[0], tok[1])}: out.append((w, CARDS[t1] * CARDS[t2]))
            if not out: out = [(self.g[("prefix", "alpha", tok[0])] + self.g[("suffix", "alpha", tok[1])], 1)]
        self.cands[tok] = out; return out

    def decode(self, w):
        if w in self.dec_u: return self.dec_u[w]
        (a, b), = self.cat[w]; return a + b

def respace(letters, rnd):
    out, i = [], 0
    while i < len(letters):
        if i == len(letters) - 1 or rnd.random() < 17 / 36: out.append(letters[i]); i += 1
        else: out.append(letters[i:i + 2]); i += 2
    return out

def generate(N, toks, sk, scale, ratio, beta, gamma, seed):
    rnd = random.Random(seed); T, i, used = [], 0, []

    def choose(tok, cur):
        opts = N.options(tok); ws = []
        for w, c in opts:
            x = c
            if cur:
                x *= ratio(cur[-1][-1], w[0]) ** beta
                if gamma and any(one_edit(w, p) for p in cur[-3:]): x *= 1 + gamma
            ws.append(x)
        return rnd.choices(opts, ws)[0][0]

    for pg_sk in sk:
        if i + sum(n for n, _ in pg_sk) > len(toks): break
        pg = []
        for n, wd in pg_sk:
            lines, cur, cl = [], [], 0
            for tok in toks[i:i + n]:
                y = choose(tok, cur)
                if cur and cl + len(y) > wd * scale: lines.append(cur); cur, cl = [], 0; y = choose(tok, cur)
                cur.append(y); cl += len(y); used.append(tok)
            lines.append(cur); pg.append(lines); i += n
        T.append(pg)
    return T, used

GRID = [(b, g) for b in (0, 1, 2, 3, 4) for g in (0, 3, 9, 27)]

def tune(N, toks, sk, scale, ratio, target, seed):
    res = []
    for b, g in GRID:
        T, _ = generate(N, toks, sk, scale, ratio, b, g, seed); e, nr, d = quick(T, target); res.append((d, b, g, e, nr))
    return min(res), res

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]), Path(sys.argv[4]); V = {L: structure(L) for L in "AB"}
    N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    letters = clean(" ".join(pliny(dl, set(range(20, 28))))); rnd = random.Random(20261218); toks = respace(letters, rnd)
    nB, nA = len(words(V["B"])), len(words(V["A"])); STREAM = {"B": toks[:nB + 3000], "A": toks[nB + 3000:nB + nA + 6000], "C": toks[nB + nA + 6000:2 * nB + nA + 9000]}
    arch = [tuple(vx.glyphs(w)) for l in open(repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt") for w in l.split()]
    tv = {L: traits(V[L]) for L in "AB"}; dv = {L: dist(V[L]) for L in "AB"}; ratio = {L: edge_ratio(V[L]) for L in "AB"}
    print("## T231: Naibbe hybrid (homophone chosen by junction flow and recency)\n")
    # control 2: plain reimplementation vs archived ciphertext (both wrapped into the B layout)
    from scorecard import wrap_into
    T0, used0 = generate(N, STREAM["B"], skeleton(V["B"]), 1.0, ratio["B"], 0, 0, 1)
    sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V["B"]))
    T0, used0 = generate(N, STREAM["B"], skeleton(V["B"]), sc, ratio["B"], 0, 0, 1)
    d0 = dist(T0); da = dist(wrap_into(arch, skeleton(V["B"]), mean_len(arch[:20000]) / mean_len(words(V["B"]))))
    ok2 = all(abs(d0[k] - da[k]) <= .1 for k in ("h1", "h2", "len"))
    print(f"Control 2, plain reimplementation vs archived Naibbe (B layout): h1 {d0['h1']:.2f} vs {da['h1']:.2f}, h2 {d0['h2']:.2f} vs {da['h2']:.2f}, "
          f"length {d0['len']:.2f} vs {da['len']:.2f}: {'PASS' if ok2 else 'FAIL'}\n", flush=True)
    # control 3: recover known beta, gamma
    skB = skeleton(V["B"]); Tk, _ = generate(N, STREAM["C"], skB, sc, ratio["B"], 2, 9, 99); tk = traits(Tk, layout=False)
    (d, b3, g3, _, _), _ = tune(N, STREAM["B"], skB, sc, ratio["B"], tk, 5)
    gi = {0: 0, 3: 1, 9: 2, 27: 3}; ok3 = abs(b3 - 2) <= 1 and abs(gi[g3] - 2) <= 1
    print(f"Control 3, known beta 2 gamma 9 recovered as beta {b3} gamma {g3}: {'PASS' if ok3 else 'FAIL'}\n", flush=True)
    dk = ["glyphs", "h1", "h2", "len", "sd"]; DL = {"glyphs": "Glyph types (>= 0.1%)", "h1": "h1 (bits)", "h2": "h2, conditional (bits)", "len": "Mean word length", "sd": "SD of word length"}
    UNT = [k for k in CORE if k not in ("edge", "near")]
    for L in "AB":
        sk = skeleton(V[L]); (d, b, g, e, nr), grid = tune(N, STREAM[L], sk, sc, ratio[L], tv[L], 5)
        print(f"### Layout {L}: tuned beta {b}, gamma {g} (edge {e:+.3f} vs {tv[L]['edge']:+.3f}, near {nr:+.1%} vs {tv[L]['near']:+.1%})\n")
        Tp, _ = generate(N, STREAM[L], sk, sc, ratio[L], 0, 0, 7); Th, used = generate(N, STREAM[L], sk, sc, ratio[L], b, g, 7)
        ok1 = [N.decode(w) for pg in Th for p in pg for l in p for w in l] == used
        print(f"Control 1, decodes exactly: {'PASS' if ok1 else 'FAIL'}\n")
        rp, rh = traits(Tp), traits(Th); qp, qh = dist(Tp), dist(Th)
        print(f"| Trait | Voynich {L} | Plain Naibbe (cards) | Hybrid |\n|---|---:|---:|---:|")
        for k in dk:
            f = (lambda v: f"{v:.0f}") if k == "glyphs" else (lambda v: f"{v:.2f}")
            print(f"| {DL[k]} | {f(dv[L][k])} | " + " | ".join(f(q[k]) + (" ✓" if dmatch(k, q[k], dv[L][k]) else " ✗") for q in (qp, qh)) + " |")
        for k in CORE:
            tag = " (tuned)" if k in ("edge", "near") else ""
            print(f"| {LABEL[k]}{tag} | {fmt(k, tv[L][k])} | " + " | ".join(fmt(k, r[k]) + (" ✓" if match(k, r[k], tv[L][k]) else " ✗") for r in (rp, rh)) + " |")
        md = [sum(not dmatch(k, q[k], dv[L][k]) for k in dk) for q in (qp, qh)]; mc = [sum(not match(k, r[k], tv[L][k]) for k in UNT) for r in (rp, rh)]
        print(f"| Distribution misses (of 5) | - | {md[0]} | {md[1]} |\n| Untuned core misses (of 7) | - | {mc[0]} | {mc[1]} |\n", flush=True)
