"""T221: word-substitution solver with a full-Bible bigram model, limited to the commonest code words.
Usage: t221_solver2.py REPO BIBLES WORK DL"""
import html, math, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure  # noqa: E402
from t215_217_218 import Model4  # noqa: E402

R = "<r>"

def full_bible(bibles, name="Latin"):
    raw = (bibles / f"{name}.xml").read_text(encoding="utf-8"); out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        out += re.findall(r"[a-z]+", html.unescape(seg).lower())
    return out

class LM:
    def __init__(self, lines, top=2000, k=1.0):
        c = Counter(w for l in lines for w in l); self.vocab = [w for w, _ in c.most_common(top)]; keep = set(self.vocab)
        lines = [[w if w in keep else R for w in l] for l in lines]
        self.uni = Counter(w for l in lines for w in l); self.N = sum(self.uni.values()); self.V = len(self.uni)
        self.bi = Counter((a, b) for l in lines for a, b in zip(l, l[1:])); self.left = Counter(a for l in lines for a in l[:-1]); self.k = k; self.cache = {}
    def lp(self, a, b):
        key = (a, b)
        if key not in self.cache:
            pu = (self.uni[b] + .5) / (self.N + .5 * self.V); self.cache[key] = math.log((self.bi[key] + self.k * pu) / (self.left[a] + self.k))
        return self.cache[key]

def solve(lines, lm, n_types=400, proposals=200000, swap_w=30, move_w=50, seed=1):
    cc = Counter(t for l in lines for t in l); ctypes = [t for t, _ in cc.most_common(n_types)]
    m = defaultdict(lambda: R); m.update(zip(ctypes, lm.vocab)); used = set(lm.vocab[:len(ctypes)])
    vrank = {w: i for i, w in enumerate(lm.vocab)}
    K = defaultdict(set)
    for i, l in enumerate(lines):
        for j, t in enumerate(l):
            if t in m:
                if j > 0: K[t].add((i, j - 1))
                if j + 1 < len(l): K[t].add((i, j))
    def ll(keys): return sum(lm.lp(m[lines[i][j]], m[lines[i][j + 1]]) for i, j in keys)
    start = dict(m); rnd = random.Random(seed); rank = {t: r for r, t in enumerate(ctypes)}; kept = 0
    for _ in range(proposals):
        x = rnd.choice(ctypes)
        if rnd.random() < .5:
            r = rank[x]; y = ctypes[rnd.randint(max(0, r - swap_w), min(len(ctypes) - 1, r + swap_w))]
            if x == y: continue
            keys = K[x] | K[y]; b = ll(keys); m[x], m[y] = m[y], m[x]
            if ll(keys) < b: m[x], m[y] = m[y], m[x]
            else: kept += 1
        else:
            r = vrank[m[x]]; w = lm.vocab[rnd.randint(max(0, r - move_w), min(len(lm.vocab) - 1, r + move_w))]
            if w in used: continue
            keys = K[x]; b = ll(keys); old = m[x]; m[x] = w
            if ll(keys) < b: m[x] = old
            else: used.discard(old); used.add(w); kept += 1
    return start, dict(m), ctypes, kept

def accuracy(lines, truth, m, types):
    ts = set(types); hit = tot = 0
    for l, tl in zip(lines, truth):
        for c, p in zip(l, tl):
            if c in ts: tot += 1; hit += m.get(c) == p
    return hit / tot, tot

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); bib = Path(sys.argv[2]); V = structure("B")
    bw = full_bible(bib); n = sum(len(ln) for pg in V for para in pg for ln in para); s0 = 200000
    pt = bw[s0:s0 + n]; rest = bw[:s0 - 5000] + bw[s0 + n + 5000:]
    M = Model4(V, pt, 1); T = M.generate(3, 27); it = iter(M.pt); lines, truth = [], []
    for pg in T:
        for para in pg:
            for ln in para: lines.append([w[1:] for w in ln]); truth.append([next(it) for _ in ln])
    back = defaultdict(set)
    for l, tl in zip(lines, truth):
        for c, p in zip(l, tl): back[c].add(p)
    assert all(len(v) == 1 for v in back.values()), "stems must code one plaintext word each"
    lm = LM([rest[i:i + 9] for i in range(0, len(rest), 9)])
    print(f"## T221: stronger solver on model 4 output (B layout, {n:,} tokens; language model {len(rest):,} words)\n")
    print("| Run | Start accuracy (400 types) | After the climb | Proposals kept |\n|---|---:|---:|---:|")
    for seed in (1, 2, 3):
        start, m, types, kept = solve(lines, lm, seed=seed)
        a0, tot = accuracy(lines, truth, start, types); a1, _ = accuracy(lines, truth, m, types)
        print(f"| seed {seed} | {a0:.1%} | {a1:.1%} | {kept:,} |", flush=True)
    print(f"\n({tot:,} tokens belong to the 400 commonest cipher types, {tot / n:.0%} of the text.)\n")
    print("Decoded lines (top-400 words only, pooled words shown as ·) vs truth:\n")
    for l, tl in list(zip(lines, truth))[200:204]:
        print("- decoded: " + " ".join(m.get(c, "·") if m.get(c, R) != R else "·" for c in l) + "\n- truth:   " + " ".join(tl))
