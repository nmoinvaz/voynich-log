"""Blind pass of the T588 recount, from the permitted reports only."""
import collections, json, math, os, random, re, sys

DL = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
DRAWS = 200

def load(keep_braces):
    pages, cur = {}, None
    for raw in open(DL, encoding="utf-8", errors="replace"):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if head:
            meta = dict(re.findall(r"\$(\w)=(\w+)", head.group(2)))
            cur = pages[head.group(1)] = {"meta": meta, "lines": []}
            continue
        m = re.match(r"<(f\w+)\.\d+,.(\w)\w*>\s+(.*)", raw)
        if not m or m.group(2) != "P":
            continue
        t = re.sub(r"<!.*?>|<%>|<\$>", "", m.group(3).strip())
        t = re.sub(r"<->|<~>", ".", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"@\d+;", "?", t)
        t = re.sub(r"[{}]", "", t) if keep_braces else re.sub(r"\{[^}]*\}", "", t)
        words = [w for w in re.split(r"[.,\s]+", t) if re.fullmatch("[a-z]+", w)]
        if words:
            pages[m.group(1)]["lines"].append(words)
    return pages

def mi(pairs):
    n = len(pairs)
    if not n:
        return 0.0
    a = collections.Counter(p[0] for p in pairs)
    b = collections.Counter(p[1] for p in pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y]))
               for (x, y), c in collections.Counter(pairs).items())

def near1(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]

def stats(v):
    m = sum(v) / len(v)
    return m, math.sqrt(sum((x - m) ** 2 for x in v) / max(1, len(v) - 1))

def ranks(v):
    order = sorted(range(len(v)), key=v.__getitem__)
    r = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r

def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0

def split_share(words):
    c = collections.Counter(words)
    common = {w for w, n in c.items() if n >= 5}
    ones = [w for w, n in c.items() if n == 1]
    return sum(any(w[:i] in common and w[i:] in common for i in range(1, len(w)))
               for w in ones) / len(ones)

def glyphs(w):
    return re.findall("cth|ckh|cph|cfh|ch|sh|.", w)

def h2(lines, unit):
    seq = []
    for l in lines:
        for w in l:
            seq += unit(w) + [" "]
    def h(c):
        n = sum(c.values())
        return -sum(x / n * math.log2(x / n) for x in c.values())
    return h(collections.Counter(zip(seq, seq[1:]))) - h(collections.Counter(seq[:-1]))

def measure(plist):
    rng = random.Random(1565)
    lines = [l for p in plist for l in p["lines"]]
    words = [w for l in lines for w in l]
    types = collections.Counter(words)
    within = lambda ls: [(a[-1], b[0]) for l in ls for a, b in zip(l, l[1:])]
    across = lambda pl: [(a[-1][-1], b[0][0]) for p in pl for a, b in zip(p, p[1:])]
    adj = lambda ls: [(a, b) for l in ls for a, b in zip(l, l[1:])]
    near_share = lambda ls: sum(near1(a, b) for a, b in adj(ls)) / len(adj(ls))
    per_page = [p["lines"] for p in plist]
    sh_edge, sh_across, sh_mi, sh_near = [], [], [], []
    for _ in range(DRAWS):
        shp = []
        for pl in per_page:
            out = []
            for l in pl:
                l = l[:]
                rng.shuffle(l)
                out.append(l)
            shp.append(out)
        flat = [l for pl in shp for l in pl]
        sh_edge.append(mi(within(flat)))
        sh_across.append(mi(across(shp)))
        shq = []
        for pl in per_page:
            pool = [w for l in pl for w in l]
            rng.shuffle(pool)
            it = iter(pool)
            shq += [[next(it) for _ in l] for l in pl]
        sh_mi.append(mi(adj(shq)))
        sh_near.append(near_share(shq))
    me, se = stats(sh_edge)
    ma, sa = stats(sh_across)
    edge = mi(within(lines)) - me
    inner = mi([(a, b) for w in words for a, b in zip(w, w[1:])])
    mw, sw = stats(sh_mi)
    mn, sn = stats(sh_near)
    ng = collections.defaultdict(set)
    for w in types:
        for i in range(len(w)):
            ng[w[:i] + "*" + w[i + 1:]].add(w)
    def has_neighbor(w):
        if any(len(ng[w[:i] + "*" + w[i + 1:]]) > 1 for i in range(len(w))):
            return True
        if any(w[:i] + w[i + 1:] in types for i in range(len(w))):
            return True
        return any(w[:i] + "*" + w[i:] in ng for i in range(len(w) + 1))
    halves = [(w[:len(w) // 2], w[len(w) // 2:]) for w in words if len(w) > 1]
    cb = collections.Counter(b for _, b in halves)
    hb = -sum(c / len(halves) * math.log2(c / len(halves)) for c in cb.values())
    vocab = [collections.Counter(w for l in p["lines"] for w in l) for p in plist]
    norm = [math.sqrt(sum(x * x for x in v.values())) for v in vocab]
    n = len(vocab)
    dist = [[1 - sum(c * vocab[j][w] for w, c in vocab[i].items()) / (norm[i] * norm[j])
             for j in range(n)] for i in range(n)]
    pos = list(range(n))
    ij = [(i, j) for i in range(n) for j in range(i + 1, n)]
    dr = ranks([dist[i][j] for i, j in ij])
    rho = pearson(ranks([j - i for i, j in ij]), dr)
    hits = 0
    for _ in range(DRAWS):
        rng.shuffle(pos)
        hits += pearson(ranks([abs(pos[i] - pos[j]) for i, j in ij]), dr) >= rho
    occ = collections.Counter(ch for w in words for ch in w)
    fin = collections.Counter(w[-1] for w in words)
    lens = [len(w) for w in words]
    ml, sl = stats(lens)
    first = words[:10000]
    return {
        "words": len(words), "edge": edge, "R": edge / inner,
        "reset": (mi(across(per_page)) - ma) / edge, "wordmi": mi(adj(lines)) - mw,
        "near": near_share(lines) / mn - 1,
        "oneedit": sum(has_neighbor(w) for w in types) / len(types),
        "halves": mi(halves) / hb, "rho": rho, "drift_p": (hits + 1) / (DRAWS + 1),
        "types": len(set(first)) * 10000 / len(first),
        "MF": max(fin[c] / occ[c] for c in occ if occ[c] >= 100), "CV": sl / ml,
        "Rlast": sum(c for _, c in fin.most_common(2)) / len(words),
        "single": sum(1 for c in types.values() if c == 1) / len(types),
        "split": split_share(words), "h2c": h2(lines, list), "h2g": h2(lines, glyphs),
        "sd": {"edge": se, "across": sa, "wordmi": sw, "near": sn},
    }

def select(pages):
    out = {"A": [], "B": []}
    for name, p in pages.items():
        lang = p["meta"].get("L")
        if lang in out and p["lines"] and name != "fRos":
            q = ord(p["meta"]["Q"]) - 64
            out[lang].append({"page": name, "quire": q, "half": 1 if q % 2 else 2,
                              "words": sum(map(len, p["lines"])), "lines": p["lines"]})
    return out

logged = json.load(open("results/t588/pages.json"))
result = {}
loaders = {}
for name, keep in (("deleted", False), ("kept", True)):
    sel = loaders[name] = select(load(keep))
    result[name + "_page_diffs"] = {
        s: [[a["page"], a["words"], b["words"]] for a, b in zip(sel[s], logged[s])
            if (a["page"], a["words"], a["quire"], a["half"]) != (b["page"], b["words"], b["quire"], b["half"])]
        + ([["count", len(sel[s]), len(logged[s])]] if len(sel[s]) != len(logged[s]) else [])
        for s in "AB"}
for name, sel in loaders.items():
    for s in "AB":
        for h, label in ((0, "0"), (1, "1"), (2, "2")):
            plist = [p for p in sel[s] if h in (0, p["half"])]
            m = measure(plist)
            m["pages"] = len(plist)
            quire = collections.Counter()
            for p in plist:
                quire[p["quire"]] += p["words"]
            m["quires"] = dict(sorted(quire.items()))
            result.setdefault(name, {}).setdefault(s, {})[label] = m
os.makedirs("results/t1565", exist_ok=True)
json.dump(result, open(sys.argv[1], "w"), indent=1, sort_keys=True)
