"""T210-T212: codebook models of a Latin text spelled with Voynich words, scored on the T209 scorecard.
Usage: codebook_models.py REPO BIBLES WORK DL"""
import random, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import one_off  # noqa: E402
from scorecard import CORE, structure, skeleton, wrap_into, words, traits, table, match, neighbor_index  # noqa: E402

OFFSET = {"A": 0, "B": 30000}

def plaintext(L, n): return vx.bible("Latin")[OFFSET[L]:OFFSET[L] + n]

def chain_words(types, k, avoid, rnd):
    """k new code words from a glyph-pair chain over Voynich types (type level), not in avoid."""
    tr = defaultdict(Counter)
    for t in types:
        s = ("^",) + t + ("$",)
        for a, b in zip(s, s[1:]): tr[a][b] += 1
    keys = {a: (list(c), list(c.values())) for a, c in tr.items()}; out, seen = [], set(avoid)
    while len(out) < k:
        w, g = [], "^"
        while len(w) <= 12:
            g = rnd.choices(*keys[g])[0]
            if g == "$": break
            w.append(g)
        w = tuple(w)
        if 2 <= len(w) <= 10 and w not in seen: seen.add(w); out.append(w)
    return out

def model0(V, L, seed=1):
    rnd = random.Random(seed); sk = skeleton(V); n = sum(m for s in sk for m, _ in s); pt = plaintext(L, n)
    lat = [w for w, _ in Counter(pt).most_common()]; vc = Counter(words(V)); voc = [w for w, _ in vc.most_common()]
    code = dict(zip(lat, voc + chain_words(list(vc), max(0, len(lat) - len(voc)), vc, rnd)))
    return wrap_into([code[w] for w in pt], sk, 1.0)

def families(vc):
    nb = neighbor_index(list(vc)); done, fam = set(), []
    for t, f in vc.most_common():
        if t in done: continue
        g = [t]; done.add(t)
        for u in sorted(nb(t), key=lambda u: (-vc[u], u)):
            if u not in done and vc[u] <= f: g.append(u); done.add(u)
        fam.append(g)
    fam.sort(key=lambda g: -sum(vc[x] for x in g)); return fam

def edge_ratio(V):
    c = Counter((a[-1], b[0]) for pg in V for para in pg for ln in para for a, b in zip(ln, ln[1:]))
    n = sum(c.values()); cx, cy = Counter(), Counter()
    for (x, y), v in c.items(): cx[x] += v; cy[y] += v
    return lambda x, y: (c[(x, y)] + .5) * n / ((cx[x] + 1) * (cy[y] + 1))

class Spelling:
    def __init__(self, V, L, seed=1):
        self.V, self.L, self.rnd = V, L, random.Random(seed); self.sk = skeleton(V); self.n = sum(m for s in self.sk for m, _ in s)
        vc = Counter(words(V)); self.pt = plaintext(L, self.n); lat = [w for w, _ in Counter(self.pt).most_common()]
        fam = families(vc); extra = chain_words(list(vc), max(0, len(lat) - len(fam)), vc, self.rnd)
        groups = fam + [[w] for w in extra]
        self.code = {w: (g, [vc[x] or 1 for x in g]) for w, g in zip(lat, groups)}
        self.ratio = edge_ratio(V); self.fam_sizes = [len(g) for g in fam]; self.n_fam = len(fam); self.n_lat = len(lat)

    def choose(self, g, base, cur, beta, gamma):
        if len(g) == 1: return g[0]
        prev = cur[-1] if cur else None; recent = cur[-3:]; ws = []
        for m, b in zip(g, base):
            w = b
            if prev is not None and beta: w *= self.ratio(prev[-1], m[0]) ** beta
            if gamma and any(m == r or one_off(m, r) for r in recent): w *= 1 + gamma
            ws.append(w)
        return self.rnd.choices(g, ws)[0]

    def generate(self, beta, gamma, seq=None, seed=7):
        self.rnd = random.Random(seed); seq = seq or self.pt; T, i = [], 0
        for sk in self.sk:
            pg = []
            for n, w in sk:
                lines, cur, cl = [], [], 0
                for x in seq[i:i + n]:
                    g, base = self.code[x]; y = self.choose(g, base, cur, beta, gamma)
                    if cur and cl + len(y) > w:
                        lines.append(cur); cur, cl = [], 0; y = self.choose(g, base, cur, beta, gamma)
                    cur.append(y); cl += len(y)
                lines.append(cur); pg.append(lines); i += n
            T.append(pg)
        return T

    def shuffled_sequence(self, seed=11):
        c = Counter(self.pt); r = random.Random(seed); ks = list(c)
        return r.choices(ks, [c[k] for k in ks], k=self.n)

def misses(r, t): return sum(not match(k, r[k], t[k]) for k in CORE)
def dist(r, t): return abs(r["edge"] - t["edge"]) / abs(t["edge"]) + abs(r["near"] - t["near"]) / abs(t["near"])

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4])
    V = {L: structure(L) for L in "AB"}; tv = {L: traits(V[L]) for L in "AB"}
    print("## T210: model 0, one code word per Latin word\n")
    m0 = {L: traits(model0(V[L], L)) for L in "AB"}
    for L in "AB": print(f"### Layout {L}\n\n" + table([(f"Voynich {L}", tv[L]), ("Model 0", m0[L])], tv[L]) + "\n")
    S = {L: Spelling(V[L], L) for L in "AB"}
    for L in "AB":
        s = S[L]; fs = sorted(s.fam_sizes, reverse=True)
        print(f"Families {L}: {s.n_fam:,} families for {s.n_lat:,} Latin word types; largest {fs[:5]}; singletons {sum(x == 1 for x in fs):,}\n")
    print("## T211: model 1 tuning on A\n\n| beta | gamma | Core misses | Edge | Near repeats | Missed traits |\n|---:|---:|---:|---:|---:|---|")
    grid = []
    for beta in (0, .5, 1, 2):
        for gamma in (0, 1, 3, 9):
            r = traits(S["A"].generate(beta, gamma), layout=False); m = misses(r, tv["A"]); grid.append((m, dist(r, tv["A"]), beta, gamma, r))
            print(f"| {beta} | {gamma} | {m} | {r['edge']:+.3f} | {r['near']:+.1%} | {', '.join(k for k in CORE if not match(k, r[k], tv['A'][k]))} |")
    m, d, beta, gamma, _ = min(grid, key=lambda x: (x[0], x[1]))
    print(f"\nChosen on A: beta {beta}, gamma {gamma} ({m} core misses).\n")
    m1 = {L: traits(S[L].generate(beta, gamma)) for L in "AB"}
    m2 = {L: traits(S[L].generate(beta, gamma, seq=S[L].shuffled_sequence())) for L in "AB"}
    for L in "AB":
        print(f"## T211/T212: layout {L}{' (held out)' if L == 'B' else ' (tuned)'}\n\n" + table([(f"Voynich {L}", tv[L]), ("Model 0", m0[L]), ("Model 1", m1[L]), ("Model 2 (no plaintext order)", m2[L])], tv[L]) + "\n")
