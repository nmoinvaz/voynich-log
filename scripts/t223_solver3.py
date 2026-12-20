"""T223: annealing word-substitution solver with a Kneser-Ney-style bigram model; positive controls on model 4 output.
Usage: t223_solver3.py REPO BIBLES WORK DL"""
import html, math, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure  # noqa: E402
from t215_217_218 import Model4  # noqa: E402
from t221_solver2 import full_bible, accuracy  # noqa: E402

R = "<r>"

def pliny(dl, books):
    s = open(dl / "pliny/phi0978.phi001.perseus-lat2.xml", encoding="utf-8").read(); out = []
    parts = re.split(r'<div type="textpart" subtype="book" n="(\d+)">', s)
    for n, body in zip(parts[1::2], parts[2::2]):
        if int(n) in books:
            t = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", body, flags=re.S); t = re.sub(r"<[^>]+>", " ", t)
            out += re.findall(r"[a-z]+", html.unescape(t).lower().replace("j", "i").replace("v", "u"))
    return out

class KN:
    def __init__(self, lines, top=2000, d=.75):
        c = Counter(w for l in lines for w in l); self.vocab = [w for w, _ in c.most_common(top)]; keep = set(self.vocab)
        lines = [[w if w in keep else R for w in l] for l in lines]
        self.bi = Counter((a, b) for l in lines for a, b in zip(l, l[1:])); self.left = Counter(a for l in lines for a in l[:-1])
        self.types_after = Counter(a for a, _ in self.bi); cont = Counter(b for _, b in self.bi); nb = len(self.bi)
        self.pc = {w: (cont[w] + .5) / (nb + .5 * (len(keep) + 1)) for w in list(keep) + [R]}; self.d = d; self.cache = {}
    def lp(self, a, b):
        key = (a, b)
        if key not in self.cache:
            pc = self.pc.get(b, 1e-6); ca = self.left[a]
            p = (max(self.bi[key] - self.d, 0) / ca + self.d * self.types_after[a] / ca * pc) if ca else pc
            self.cache[key] = math.log(p)
        return self.cache[key]

def anneal(lines, lm, n_types=400, proposals=600000, t0=5.0, t1=.05, swap_w=30, move_w=50, seed=1):
    cc = Counter(t for l in lines for t in l); ctypes = [t for t, _ in cc.most_common(n_types)]
    m = defaultdict(lambda: R); m.update(zip(ctypes, lm.vocab)); used = set(lm.vocab[:len(ctypes)]); vrank = {w: i for i, w in enumerate(lm.vocab)}
    K = defaultdict(set)
    for i, l in enumerate(lines):
        for j, t in enumerate(l):
            if t in m:
                if j > 0: K[t].add((i, j - 1))
                if j + 1 < len(l): K[t].add((i, j))
    def ll(keys): return sum(lm.lp(m[lines[i][j]], m[lines[i][j + 1]]) for i, j in keys)
    total = ll({(i, j) for i, l in enumerate(lines) for j in range(len(l) - 1)})
    rnd = random.Random(seed); rank = {t: r for r, t in enumerate(ctypes)}; best, bestm = total, dict(m); g = (t1 / t0) ** (1 / proposals)
    T = t0
    for _ in range(proposals):
        T *= g; x = rnd.choice(ctypes)
        if rnd.random() < .5:
            r = rank[x]; y = ctypes[rnd.randint(max(0, r - swap_w), min(len(ctypes) - 1, r + swap_w))]
            if x == y: continue
            keys = K[x] | K[y]; b = ll(keys); m[x], m[y] = m[y], m[x]; dlt = ll(keys) - b
            if dlt < 0 and rnd.random() >= math.exp(dlt / T): m[x], m[y] = m[y], m[x]; continue
        else:
            r = vrank[m[x]]; w = lm.vocab[rnd.randint(max(0, r - move_w), min(len(lm.vocab) - 1, r + move_w))]
            if w in used: continue
            keys = K[x]; b = ll(keys); old = m[x]; m[x] = w; dlt = ll(keys) - b
            if dlt < 0 and rnd.random() >= math.exp(dlt / T): m[x] = old; continue
            used.discard(old); used.add(w)
        total += dlt
        if total > best: best, bestm = total, dict(m)
    return bestm, ctypes, best

def best_of(lines, lm, restarts=3, **kw):
    runs = [anneal(lines, lm, seed=s, **kw) for s in range(1, restarts + 1)]
    return max(runs, key=lambda r: r[2])

def model_lines(V, pt):
    M = Model4(V, pt, 1); T = M.generate(3, 27); it = iter(M.pt); lines, truth = [], []
    for pg in T:
        for para in pg:
            for ln in para: lines.append([w[1:] for w in ln]); truth.append([next(it) for _ in ln])
    return lines, truth

def lm_lines(ws): return [ws[i:i + 9] for i in range(0, len(ws), 9)]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); bib, dl = Path(sys.argv[2]), Path(sys.argv[4]); V = structure("B")
    bw = [w.replace("j", "i").replace("v", "u") for w in full_bible(bib)]; n = sum(len(ln) for pg in V for para in pg for ln in para)
    def run(name, Vx, pt, lmw):
        lines, truth = model_lines(Vx, pt); lm = KN(lm_lines(lmw)); start = {t: w for t, w in zip([t for t, _ in Counter(t for l in lines for t in l).most_common(400)], lm.vocab)}
        m, types, _ = best_of(lines, lm); a0, tot = accuracy(lines, truth, start, types); a1, _ = accuracy(lines, truth, m, types)
        print(f"| {name} | {sum(map(len, lines)):,} | {a0:.1%} | {a1:.1%} | {tot / sum(map(len, lines)):.0%} |", flush=True); return a1, m, lines, truth
    print("## T223: annealing solver on model 4 output\n\n| Case | Tokens | Start accuracy (400 types) | After annealing | Share of text in the 400 types |\n|---|---:|---:|---:|---:|")
    main = []
    for off in (100000, 200000, 300000):
        a, m, lines, truth = run(f"Bible plaintext at {off:,}, Bible model", V, bw[off:off + n], bw[:off - 5000] + bw[off + n + 5000:]); main.append(a)
        if off == 200000: keep = (m, lines, truth)
    print(f"| Mean of the three (the rule) | | | {sum(main) / 3:.1%} | |", flush=True)
    half = [pg for pg in V][:len(V) // 2]; n2 = sum(len(ln) for pg in half for para in pg for ln in para)
    run("Exploratory: half length", half, bw[200000:200000 + n2], bw[:195000] + bw[200000 + n2 + 5000:])
    run("Exploratory: double length", V + V, bw[200000:200000 + 2 * n], bw[:195000] + bw[200000 + 2 * n + 5000:])
    pl = pliny(dl, set(range(20, 28))); other = pliny(dl, set(range(1, 20)) | set(range(28, 38)))
    run("Exploratory: Pliny plaintext, Bible model", V, pl[:n], bw)
    run("Exploratory: Pliny plaintext, model from Pliny's other books", V, pl[:n], other)
    m, lines, truth = keep
    print("\nDecoded lines at offset 200,000 (top-400 words; others ·) vs truth:\n")
    for l, tl in list(zip(lines, truth))[300:304]:
        print("- decoded: " + " ".join(m.get(c, R) if m.get(c, R) != R else "·" for c in l) + "\n- truth:   " + " ".join(tl))
