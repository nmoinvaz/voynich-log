import collections, math, os, random, re, statistics, sys

PATH = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")


def clean(text, braces):
    text = re.sub(r"<!.*?>", "", text).replace("<->", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if braces == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    text = re.sub(r"@\d+;", "?", text)
    return text.lower()


def glyphs(word):
    return re.findall(r"cth|ckh|cph|cfh|ch|sh|[a-z?]", word)


def load(braces):
    paras = {"A": [], "B": []}
    lang, cur = None, None

    def close():
        nonlocal cur
        if cur and lang in paras:
            lines = [l for l in cur[1:] if l]
            if lines:
                paras[lang].append(lines)
        cur = None

    for raw in open(PATH, encoding="utf-8", errors="replace"):
        if raw.startswith("#"):
            continue
        head = re.match(r"<(f\w+)>", raw)
        if head:
            close()
            m = re.search(r"\$L=(\w)", raw)
            lang = m.group(1) if m else None
            continue
        m = re.match(r"<f\w+\.\d+\w*,.(\w)\w*[^>]*>\s*(.*)", raw)
        if not m or m.group(1) != "P":
            continue
        text = m.group(2)
        if "<%>" in text:
            close()
            cur = []
        if cur is None:
            cur = []
        words = [glyphs(w) for w in re.split(r"[.,\s]+", clean(text, braces))]
        cur.append([w for w in words if w])
        if "<$>" in text:
            close()
    close()
    return paras


def lev(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1]


def mi(pairs):
    n = len(pairs)
    joint = collections.Counter(pairs)
    left = collections.Counter(a for a, _ in pairs)
    right = collections.Counter(b for _, b in pairs)
    return sum(c / n * math.log2(c * n / (left[a] * right[b]))
               for (a, b), c in sorted(joint.items()))


def measure(paras, seed, draws=500):
    cache = {}
    ids, table = [], []
    for lines in paras:
        ids.append(list(range(len(table), len(table) + len(lines))))
        table.extend(tuple(line[0]) for line in lines)

    def ok(i, j):
        key = (table[i], table[j])
        if key not in cache:
            a, b = key
            cache[key] = (a[0] != b[0] and "?" not in (a[0], b[0]) and lev(a, b) > 2)
        return cache[key]

    def pairs(order, lag):
        return [(table[i][0], table[j][0])
                for p in order for i, j in zip(p, p[lag:]) if ok(i, j)]

    p1, p2 = pairs(ids, 1), pairs(ids, 2)
    m1, m2 = mi(p1), mi(p2)
    rng = random.Random(seed)
    order = [list(p) for p in ids]
    n1, nd = [], []
    for _ in range(draws):
        for p in order:
            rng.shuffle(p)
        a, b = mi(pairs(order, 1)), mi(pairs(order, 2))
        n1.append(a)
        nd.append(a - b)
    return {"pairs1": len(p1), "pairs2": len(p2), "mi1": m1, "mi2": m2,
            "z1": (m1 - statistics.fmean(n1)) / statistics.pstdev(n1),
            "zd": (m1 - m2 - statistics.fmean(nd)) / statistics.pstdev(nd),
            "null1_mean": statistics.fmean(n1), "null1_sd": statistics.pstdev(n1),
            "nulld_mean": statistics.fmean(nd), "nulld_sd": statistics.pstdev(nd),
            "paragraphs": len(paras), "lines": len(table)}


def main():
    for braces in ("keep", "delete"):
        paras = load(braces)
        for lang in "AB":
            r = measure(paras[lang], 1379)
            print(braces, lang, " ".join(
                f"{k}={v:.4f}" if isinstance(v, float) else f"{k}={v}" for k, v in r.items()))


if __name__ == "__main__":
    main()
