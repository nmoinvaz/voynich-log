"""Second pass of the T588 recount under the reviewed code's convention, standard library only.
Usage: env PYTHONHASHSEED=K python3.14 -B -s scripts/t1565_recount.py OUT.json"""
import collections, json, math, os, random, re, statistics, sys

ZL = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
C = collections.Counter


def load():
    """section -> pages -> paragraphs -> lines -> glyph-tuple words, plus page names and quires."""
    lang, quire, out, names = {}, {}, {"A": [], "B": []}, {"A": [], "B": []}
    last = {"A": None, "B": None}
    for raw in open(ZL, encoding="utf-8"):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if head:
            meta = dict(re.findall(r"\$(\w)=([^\s>]+)", head[2]))
            quire[head[1]] = meta.get("Q")
            if re.fullmatch(r"f\d+[rv]\d?", head[1]) and meta.get("L") in out:
                lang[head[1]] = meta["L"]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start = "<%>" in t or m[3] == "@"
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        words = [tuple(GLYPH.findall(x)) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if not words:
            continue
        s = lang[m[1]]
        if m[1] != last[s]:
            out[s].append([])
            names[s].append((m[1], ord(quire[m[1]]) - 64))
            last[s] = m[1]
        if start or not out[s][-1]:
            out[s][-1].append([])
        out[s][-1][-1].append(words)
    return out, names


def mi(pairs):
    n = len(pairs)
    a, b = C(x for x, _ in pairs), C(y for _, y in pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in C(pairs).items())


def entropy(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def pair_excess(pairs):
    firsts, base = [a for a, _ in pairs], 0
    for s in range(5):
        second = [b for _, b in pairs]
        random.Random(s).shuffle(second)
        base += mi(list(zip(firsts, second)))
    return mi(pairs) - base / 5


def one_off(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


def se(values):
    return statistics.stdev(values) / math.sqrt(len(values))


def js(a, b):
    na, nb, d = sum(a.values()), sum(b.values()), 0
    for k in set(a) | set(b):
        p, q = a[k] / na, b[k] / nb
        m = (p + q) / 2
        d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
    return d / 2


def spearman(x, y):
    def ranks(v):
        r = [0] * len(v)
        for k, i in enumerate(sorted(range(len(v)), key=v.__getitem__)):
            r[i] = k
        return r
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(x), sum(ry) / len(x)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return num / (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** .5


def measure(T):
    lines = [l for pg in T for para in pg for l in para]
    words = [w for l in lines for w in l]
    pages = [[w for para in pg for l in para for w in l] for pg in T]
    by_page = [[l for para in pg for l in para] for pg in T]
    ses, rnd = {}, random.Random(448)

    cross = lambda ps: [(p[i][-1], p[i + 1][0]) for p in ps for i in range(len(p) - 1)]
    nulls = []
    for s in range(5):
        r = random.Random(s)
        nulls.append(mi(cross([r.sample(p, len(p)) for p in pages])))
    edge = mi(cross(pages)) - sum(nulls) / 5
    inner = mi([(x, y) for w in words for x, y in zip(w, w[1:])])
    ses["edge"], ses["R"] = se(nulls), se(nulls) / inner

    within = [(a[-1], b[0]) for l in lines for a, b in zip(l, l[1:])]
    across = [(x[-1][-1], y[0][0]) for pg in T for para in pg for x, y in zip(para, para[1:])]
    n = min(len(within), len(across))
    da = [pair_excess(rnd.sample(across, n)) for _ in range(20)]
    dw = [pair_excess(rnd.sample(within, n)) for _ in range(20)]
    ea, ew = sum(da) / 20, sum(dw) / 20
    ses["reset"] = math.hypot(se(da) / ew, ea * se(dw) / ew ** 2)

    wp = [(a, b) for l in lines for a, b in zip(l, l[1:])]
    k = min(4000, len(wp))
    dm = [pair_excess(rnd.sample(wp, k)) for _ in range(10)]
    ses["wordmi"] = se(dm)

    def repeats(ps):
        hit = tot = 0
        for pg in ps:
            for l in pg:
                for i, w in enumerate(l):
                    hit += (i > 0 and l[i - 1] == w) or any(one_off(w, x) for x in l[max(0, i - 3):i])
                    tot += 1
        return hit / tot

    def shuffled(ps):
        out = []
        for pg in ps:
            flat = [w for l in pg for w in l]
            rnd.shuffle(flat)
            it = iter(flat)
            out.append([[next(it) for _ in l] for l in pg])
        return out

    observed = repeats(by_page)
    dn = [repeats(shuffled(by_page)) for _ in range(20)]
    mean_dn = sum(dn) / 20
    near = observed / mean_dn - 1
    ses["near"] = observed / mean_dn ** 2 * se(dn)

    first = C(words[:10000])
    holes = collections.defaultdict(set)
    for u in first:
        holes[u].add(u)
        for i in range(len(u)):
            holes[u[:i] + u[i + 1:]].add(u)

    def neighbor(t):
        found = set(holes.get(t, ()))
        for i in range(len(t)):
            found |= holes.get(t[:i] + t[i + 1:], set())
        return any(one_off(t, u) for u in found)

    repeated = [w for w, v in first.items() if v >= 2]
    oneedit = sum(neighbor(w) for w in repeated) / len(repeated)

    hp = [(w[:len(w) // 2], w[len(w) // 2:]) for w in words if len(w) >= 4]
    ha, hb = C(a for a, _ in hp), C(b for _, b in hp)
    halves = pair_excess(hp) / min(entropy(ha), entropy(hb))
    hn = []
    for s in range(5):
        second = [b for _, b in hp]
        random.Random(s).shuffle(second)
        hn.append(mi(list(zip((a for a, _ in hp), second))))
    ses["halves"] = se(hn) / min(entropy(ha), entropy(hb))

    r = random.Random(5)
    cut = [C(r.sample(p, 80)) for p in pages if len(p) >= 80]
    ij = [(i, j) for i in range(len(cut)) for j in range(i + 1, len(cut))]
    d = [js(cut[i], cut[j]) for i, j in ij]
    rho = spearman(d, [j - i for i, j in ij])
    r, hits = random.Random(6), 0
    for _ in range(200):
        perm = list(range(len(cut)))
        r.shuffle(perm)
        hits += spearman(d, [abs(perm[j] - perm[i]) for i, j in ij]) >= rho

    rnd = random.Random(448)
    long = [w for w in words if len(w) >= 2]
    ends = []
    for _ in range(200):
        i = rnd.randrange(len(long) - 150)
        win = long[i:i + 150]
        tot = C(s for w in win for s in w)
        fin = C(w[-1] for w in win)
        ends.append(sum(fin[w[-1]] / tot[w[-1]] for w in win) / len(win))
    ses["MF"] = se(ends)
    lengths = [len(w) for w in words]

    pre = C(w[:-1] for w in long)
    kept = [w for w in long if pre[w[:-1]] >= 20]
    X, Y = [w[:-1] for w in kept], [w[-1] for w in kept]
    hy = entropy(C(Y))
    ln = [mi(list(zip(X, rnd.sample(Y, len(Y))))) for _ in range(20)]
    rlast = (mi(list(zip(X, Y))) - statistics.mean(ln)) / hy
    ses["Rlast"] = se(ln) / hy

    wc = C(words)
    common = {w for w, v in wc.items() if v >= 5}
    once = [w for w, v in wc.items() if v == 1]
    split = sum(any(w[:i] in common and w[i:] in common for i in range(1, len(w))) for w in once) / len(once)

    gp = [(a[-1], b[0]) for l in lines for a, b in zip(l, l[1:])]
    r, ys = random.Random(0), [y for _, y in gp]
    gn = [mi(list(zip((x for x, _ in gp), r.sample(ys, len(ys))))) for _ in range(20)]
    ses["gates_edge"] = se(gn)

    def stream(ls):
        out = []
        for l in ls:
            for w in l:
                out.extend(w)
                out.append(" ")
        return out

    def h(seq):
        return entropy(C(seq)), entropy(C(zip(seq, seq[1:]))) - entropy(C(seq[:-1]))

    h1g, h2g = h(stream(lines))
    h1c, h2c = h(stream([[tuple("".join(w)) for w in l] for l in lines]))
    return {
        "t448": {"edge": edge, "R": edge / inner, "reset": ea / ew, "wordmi": sum(dm) / 10, "near": near,
                 "oneedit": oneedit, "halves": halves, "drift": [rho, (1 + hits) / 201],
                 "types": len(set(words[:10000])) * 10000 / min(10000, len(words)),
                 "MF": statistics.mean(ends), "CV": statistics.pstdev(lengths) / statistics.mean(lengths), "Rlast": rlast},
        "near": near, "split": split,
        "gates": {"tokens": len(words), "edge": mi(gp) - sum(gn) / 20, "single": len(once) / len(wc),
                  "h1c": h1c, "h1g": h1g, "h2c": h2c, "h2g": h2g},
        "mean_len": sum(lengths) / len(lengths), "se": ses, "drift_hits": hits, "drift_pages": len(cut),
    }


def main():
    text, names = load()
    out = {"pages": {}, "measures": {}}
    for s in "AB":
        out["pages"][s] = [{"page": p, "quire": q, "half": 1 if q % 2 else 2,
                            "words": sum(len(l) for para in text[s][i] for l in para)}
                           for i, (p, q) in enumerate(names[s])]
        out["measures"][s] = {}
        for h in (0, 1, 2):
            T = [pg for pg, (_, q) in zip(text[s], names[s]) if h == 0 or (1 if q % 2 else 2) == h]
            out["measures"][s][str(h)] = measure(T)
    json.dump(out, open(sys.argv[1], "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
