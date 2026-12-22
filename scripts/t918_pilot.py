"""T918 pilot, the runs behind the power and control figures in issue #521. Plants and controls only: each group's words are
shuffled on loading, so the real page order is never scored. Usage: t918_pilot.py"""
import random, re, sys
from collections import Counter, defaultdict
from math import lgamma
from pathlib import Path

import numpy as np

SC = Path(__file__).resolve().parent
sys.path.insert(0, str(SC))
import t859_surprisal as B
from t884_reader import bible_tokens

DL = "/Users/nathan/Source/voynich-log/dl"
REPO = "/Users/nathan/Source/voynich-research"
K, BLOCK = 3, 0


def margins(reading, L):
    """[(group, [words])] per page; words are shuffled within group before anything sees them."""
    text = (Path(DL) / f"ivtff/{reading}-n.txt").read_text()
    meta, pages = {}, defaultdict(list)
    for raw in text.split("\n"):
        h = re.match(r"<(f\w+)>\s*<!(.*)>", raw)
        if h: meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); continue
        m = re.match(r"<(f\w+)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m or not m[4].startswith("P") or meta.get(m[1], {}).get("L") != L: continue
        t = re.sub(r"<[-~]>", ".", m[5])
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t); t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        pages[m[1]] += [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
    out = [(f"{meta[p].get('I')}{meta[p].get('H')}", w) for p, w in pages.items() if w]
    rng = random.Random("pilot-shuffle")
    pool = defaultdict(list)
    for g, w in out: pool[g] += w
    for v in pool.values(): rng.shuffle(v)
    res, at = [], Counter()
    for g, w in out:
        res.append((g, pool[g][at[g]:at[g] + len(w)])); at[g] += len(w)
    return res


def pour(words, pages):
    out, a = [], 0
    for g, w in pages: out.append((g, words[a:a + len(w)])); a += len(w)
    assert a <= len(words), (a, len(words))
    return out


def blocked(pages):
    if not BLOCK: return pages
    size, seen, out = Counter(g for g, _ in pages), Counter(), []
    for g, w in pages:
        nb = max(1, size[g] // BLOCK)
        out.append((f"{g}#{min(seen[g] // BLOCK, nb - 1)}", w)); seen[g] += 1
    return out


def halves(pages):
    seen, out = Counter(), ([], [])
    for g, w in pages: out[seen[g] % 2].append((g, w)); seen[g] += 1
    return out


def dispersion(half, types):
    groups = defaultdict(list)
    for g, w in half: groups[g].append(Counter(w))
    idx = {t: i for i, t in enumerate(types)}
    obs, exp, n_t = np.zeros(len(types)), np.zeros(len(types)), np.zeros(len(types))
    for pages in groups.values():
        sizes = [sum(c.values()) for c in pages]; N = sum(sizes)
        tot = Counter()
        for c in pages:
            for t, n in c.items():
                if t in idx: tot[t] += n; obs[idx[t]] += 1
        cache = {}
        for t, n in tot.items():
            if n not in cache:
                cache[n] = sum(1.0 if N - s < n else 1 - np.exp(lgamma(N - s + 1) - lgamma(N - s - n + 1) - lgamma(N + 1) + lgamma(N - n + 1)) for s in sizes)
            exp[idx[t]] += cache[n]; n_t[idx[t]] += n
    return obs / exp, n_t


def features(types, n):
    tok = [["^"] + B.TOK.findall(w) + ["$"] for w in types]
    uni = Counter(g for t in tok for g in t[1:-1]); bi = Counter((a, b) for t in tok for a, b in zip(t, t[1:]))
    U = [g for g, c in uni.items() if c >= 10]; Bi = [g for g, _ in bi.most_common(40)]
    X = []
    for t, k in zip(tok, n):
        cu = Counter(t[1:-1]); cb = Counter(zip(t, t[1:]))
        X.append([1, np.log(k), np.log(k) ** 2, 1 / k, len(t) - 2] + [cu[g] for g in U] + [cb[g] for g in Bi])
    return np.array(X, float)


def resid(d, X, w):
    pen = np.full(X.shape[1], 1.0); pen[:4] = 0
    A = X * w[:, None]
    beta = np.linalg.solve(A.T @ X + np.diag(pen), A.T @ d)
    return d - X @ beta


def stat(pages, rng=None, perms=0):
    a, b = halves(blocked(pages))
    ca, cb = Counter(x for _, w in a for x in w), Counter(x for _, w in b for x in w)
    types = sorted(t for t in ca if ca[t] >= K and cb[t] >= K)
    (da, na), (db, nb) = dispersion(a, types), dispersion(b, types)
    w = np.sqrt(np.minimum(na, nb))
    ra, rb = resid(da, features(types, na), w), resid(db, features(types, nb), w)

    def corr(x, y):
        x = x - np.average(x, weights=w); y = y - np.average(y, weights=w)
        return float((w * x * y).sum() / np.sqrt((w * x * x).sum() * (w * y * y).sum()))

    return corr(ra, rb), len(types)


def plant_content(pages, share, kappa, rng):
    """A share of the frequent types moves its tokens to its own favored pages within each group (page sizes and counts kept)."""
    out = [(g, list(w)) for g, w in pages]
    cnt = Counter(x for _, w in out for x in w)
    types = sorted(t for t, n in cnt.items() if n >= 2 * K)
    chosen = set(rng.sample(types, int(share * len(types))))
    groups = defaultdict(list)
    for i, (g, _) in enumerate(out): groups[g].append(i)
    nr = np.random.default_rng(rng.getrandbits(64))
    for ids in groups.values():
        slots = [(i, j) for i in ids for j in range(len(out[i][1]))]
        words = [out[i][1][j] for i, j in slots]
        room = np.array([len(out[i][1]) for i in ids], float)
        placed = {i: [] for i in ids}
        rest = [x for x in words if x not in chosen]
        for t in sorted({x for x in words if x in chosen}):
            fav = nr.gamma(kappa, size=len(ids))
            for _ in range(words.count(t)):
                p = fav * room; k = nr.choice(len(ids), p=p / p.sum()); placed[ids[k]].append(t); room[k] -= 1
        rng.shuffle(rest); a = 0
        for i in ids:
            need = len(out[i][1]) - len(placed[i])
            w = placed[i] + rest[a:a + need]; a += need; rng.shuffle(w); out[i] = (out[i][0], w)
    return out


FAMS = [r"ee", r"^ch|^sh", r"sh", r"k", r"t", r"edy$", r"dy$", r"^qo", r"^o", r"ii", r"ain$|aiin$", r"ol$|or$", r"^d", r"al$|ar$"]


def plant_style(pages, sd, rng):
    """Each page favors or shuns whole spelling families, with no type having a habit of its own."""
    nr = np.random.default_rng(rng.getrandbits(64))
    out = [None] * len(pages)
    groups = defaultdict(list)
    for i, (g, _) in enumerate(pages): groups[g].append(i)
    for ids in groups.values():
        words = [x for i in ids for x in pages[i][1]]; rng.shuffle(words)
        F = {t: np.array([bool(re.search(f, t)) for f in FAMS], float) for t in set(words)}
        style = nr.normal(0, sd, size=(len(ids), len(FAMS)))
        room = np.array([len(pages[i][1]) for i in ids], float)
        placed = [[] for _ in ids]
        for x in words:
            p = room * np.exp(style @ F[x]); k = nr.choice(len(ids), p=p / p.sum()); placed[k].append(x); room[k] -= 1
        for i, w in zip(ids, placed): out[i] = (pages[i][0], w)
    return out


def q(v): return f"mean {np.mean(v):+.3f} sd {np.std(v):.3f} min {min(v):+.3f} max {max(v):+.3f}"


def plant_style_pooled(pages, fams, sd, rho, rng):
    """plant_style with an AR(1) walk in page order, dealing from the whole cell's words rather than each group's."""
    nr = np.random.default_rng(rng.getrandbits(64))
    walk = np.zeros((len(pages), len(fams))); walk[0] = nr.normal(0, sd, len(fams))
    for i in range(1, len(pages)): walk[i] = rho * walk[i - 1] + np.sqrt(1 - rho * rho) * nr.normal(0, sd, len(fams))
    words = [x for _, w in pages for x in w]; rng.shuffle(words)
    F = {t: np.array([bool(re.search(f, t)) for f in fams], float) for t in set(words)}
    room = np.array([len(w) for _, w in pages], float); placed = [[] for _ in pages]
    for x in words:
        p = room * np.exp(walk @ F[x]); k = nr.choice(len(pages), p=p / p.sum()); placed[k].append(x); room[k] -= 1
    return [(g, w) for (g, _), w in zip(pages, placed)]


UNNAMED = [r"eed", r"^qok", r"^cho", r"eey$", r"^o[kt]e", r"da?iin", r"^[cs]h.*dy$", r"lk", r"ched", r"qokee"]


def run(label, make):
    v = [stat(make(random.Random(f"g:{label}:{i}")))[0] for i in range(200)]
    print(label, q(v), "| >=.16:", sum(x >= .16 for x in v), "<=.08:", sum(x <= .08 for x in v), flush=True)


if __name__ == "__main__":
    for L in ("B", "A"):
        M = margins("ZL3b", L)
        run(f"{L} shuffle", lambda r: plant_content(M, 0, 1, r))
        run(f"{L} content", lambda r: plant_content(M, .3, 1, r))
        # the second call deals the words again, so only the unnamed families carry a page preference in these two rows
        run(f"{L} style", lambda r: plant_style_pooled(plant_style_pooled(M, FAMS, .3, 0, r), UNNAMED, .6, 0, r))
        run(f"{L} style-drift", lambda r: plant_style_pooled(plant_style_pooled(M, FAMS, .3, .9, r), UNNAMED, .6, .9, r))
    M = margins("ZL3b", "B"); N = sum(len(w) for _, w in M)
    nat = {l: bible_tokens(DL, l)[0] for l in B.NAT}
    timm = [[x for l in t for x in l] for t in B.timm()]
    naib = [x for l in B.naibbe(REPO) for x in l]
    print("Bibles", q([stat(pour(w[int(f * len(w)):], M))[0] for w in nat.values() for f in (0, .4) if int(f * len(w)) + N <= len(w)]))
    print("Timm  ", q([stat(pour(t, M))[0] for t in timm]))
    print("Naibbe", q([stat(pour(naib[a:], M))[0] for a in range(0, len(naib) - N + 1, max(1, (len(naib) - N) // 8))]))
