"""T220: word-substitution solver (frequency-rank start + bigram hill climbing), positive control on model 3 output.
Usage: t220_solver.py REPO BIBLES WORK DL"""
import math, random, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure  # noqa: E402
from t213_model3 import Junction  # noqa: E402

class LM:
    def __init__(self, lines, k=1.0):
        self.uni = Counter(w for l in lines for w in l); self.N = sum(self.uni.values()); self.V = len(self.uni) + 1
        self.bi = Counter((a, b) for l in lines for a, b in zip(l, l[1:])); self.left = Counter(a for l in lines for a in l[:-1]); self.k = k
        self.cache = {}
    def pu(self, b): return (self.uni[b] + .5) / (self.N + .5 * self.V)
    def lp(self, a, b):
        key = (a, b)
        if key not in self.cache: self.cache[key] = math.log((self.bi[key] + self.k * self.pu(b)) / (self.left[a] + self.k))
        return self.cache[key]

def solve(cipher_lines, lm, proposals=300000, window=20, seed=1, truth=None):
    """cipher_lines: lists of cipher tokens. Returns the mapping cipher type -> plaintext word."""
    cc = Counter(t for l in cipher_lines for t in l); ctypes = [t for t, _ in cc.most_common()]
    ptypes = [w for w, _ in lm.uni.most_common()]; ptypes += [f"<unk{i}>" for i in range(max(0, len(ctypes) - len(ptypes)))]
    m = dict(zip(ctypes, ptypes)); spare = ptypes[len(ctypes):]
    seq = [(i, j) for i, l in enumerate(cipher_lines) for j in range(len(l))]
    pos = defaultdict(list)
    for i, l in enumerate(cipher_lines):
        for j, t in enumerate(l): pos[t].append((i, j))
    def pair_terms(t, mp):
        """Log likelihood of every bigram touching a token of type t, under mapping mp; bigrams counted once via a set."""
        keys = set()
        for i, j in pos[t]:
            if j > 0: keys.add((i, j - 1))
            if j + 1 < len(cipher_lines[i]): keys.add((i, j))
        return keys
    def ll_keys(keys, mp):
        return sum(lm.lp(mp[cipher_lines[i][j]], mp[cipher_lines[i][j + 1]]) for i, j in keys)
    K = {t: list(pair_terms(t, m)) for t in ctypes}
    rnd = random.Random(seed); start = dict(m); acc = []
    rank = {t: r for r, t in enumerate(ctypes)}
    for step in range(proposals):
        x = ctypes[min(len(ctypes) - 1, int(rnd.paretovariate(0.6)) - 1)] if rnd.random() < .5 else rnd.choice(ctypes)
        r = rank[x]; lo, hi = max(0, r - window), min(len(ctypes) - 1, r + window); y = ctypes[rnd.randint(lo, hi)]
        if x == y: continue
        keys = set(K[x]).union(K[y]) if len(K[x]) + len(K[y]) < 4000 else set(K[x]) | set(K[y]); before = ll_keys(keys, m)
        m[x], m[y] = m[y], m[x]
        if ll_keys(keys, m) < before: m[x], m[y] = m[y], m[x]
        if truth and step % 50000 == 0: acc.append((step, accuracy(cipher_lines, m, truth)[0]))
    return start, m, acc

def accuracy(cipher_lines, m, truth, top=None):
    cc = Counter(t for l in cipher_lines for t in l); keep = set(t for t, _ in cc.most_common(top)) if top else None
    hit = tot = 0
    for l, tl in zip(cipher_lines, truth):
        for c, p in zip(l, tl):
            if keep is None or c in keep: tot += 1; hit += m[c] == p
    return hit / tot, tot

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); V = structure("B"); J = Junction(V, "B")
    T = J.generate(2, 9); pt = iter(J.pt)
    cipher, truth = [], []
    for pg in T:
        for para in pg:
            for ln in para: cipher.append([w[1:] for w in ln]); truth.append([next(pt) for _ in ln])
    assert all(J.code[p] == c for l, tl in zip(cipher, truth) for c, p in zip(l, tl))
    la = vx.bible("Latin"); lm = LM([la[i:i + 9] for i in range(0, 30000, 9)])
    start, m, curve = solve(cipher, lm, proposals=int(sys.argv[5]) if len(sys.argv) > 5 else 300000, truth=truth)
    print("## T220: word-substitution solver on model 3 output (B layout, 23k tokens)\n\n| Mapping | Token accuracy | 100 commonest cipher types |\n|---|---:|---:|")
    for name, mp in (("Frequency-rank start", start), ("After hill climbing", m)):
        a, _ = accuracy(cipher, mp, truth); b, n = accuracy(cipher, mp, truth, top=100)
        print(f"| {name} | {a:.1%} | {b:.1%} ({n:,} tokens) |")
    print("\n| Proposals | Accuracy |\n|---:|---:|\n" + "\n".join(f"| {s:,} | {a:.1%} |" for s, a in curve) + "\n")
    print("Sample decoded line vs truth:\n")
    for l, tl in list(zip(cipher, truth))[100:104]: print("- decoded: " + " ".join(m[c] for c in l) + "\n- truth:   " + " ".join(tl))
