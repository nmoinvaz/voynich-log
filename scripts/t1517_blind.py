"""Blind recount of the word-edge MI excess per hand. Usage: t1517_blind.py ZL3b-n.txt"""
import collections, math, random, re, sys

def load(path, keep_braces):
    pages, cur = [], None
    for raw in open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"<(f[^.>]+)>\s+<!(.*)>", raw)
        if m:
            meta = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
            cur = {"name": m.group(1), "L": meta.get("L"), "H": meta.get("H"), "lines": []}
            pages.append(cur)
            continue
        m = re.match(r"<f[^.>]+\.\d+\w*,.(\w)\w?[^>]*>\s+(.*)", raw)
        if not m or m.group(1) != "P":
            continue
        t = re.sub(r"<![^>]*>|<%>|<\$>", "", m.group(2)).replace("<->", ".")
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = t.replace("{", "").replace("}", "") if keep_braces else re.sub(r"\{[^}]*\}", "", t)
        t = re.sub(r"@\d+;", "?", t).replace("'", "")
        words = [w for w in re.split(r"[.,\s]+", t) if w]
        if words:
            cur["lines"].append(words)
    return pages

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")

def pairs(lines):
    out = []
    for line in lines:
        for a, b in zip(line, line[1:]):
            out.append(None if "?" in a or "?" in b else (GLYPH.findall(a)[-1], GLYPH.findall(b)[0]))
    return out

def mi(ps):
    n = len(ps)
    j = collections.Counter(ps)
    x = collections.Counter(p[0] for p in ps)
    y = collections.Counter(p[1] for p in ps)
    return sum(c / n * math.log2(c * n / (x[a] * y[b])) for (a, b), c in j.items())

def shuffle(lines, rng):
    words = [w for l in lines for w in l]
    rng.shuffle(words)
    it = iter(words)
    return [[next(it) for _ in l] for l in lines]

def draw(pages, n, rng):
    real, shuf = [], []
    while len(real) < n:
        p = rng.choice(pages)
        s = shuffle(p["lines"], rng)
        # a position is kept only if readable in both, so both sides have n pairs
        for a, b in zip(pairs(p["lines"]), pairs(s)):
            if a is not None and b is not None:
                real.append(a)
                shuf.append(b)
    return mi(real[:n]) - mi(shuf[:n])

def pct(v, q):
    s = sorted(v)
    k = (len(s) - 1) * q
    i = int(k)
    return s[i] + (s[min(i + 1, len(s) - 1)] - s[i]) * (k - i)

def main():
    for keep in (True, False):
        pages = load(sys.argv[1], keep)
        groups = collections.defaultdict(list)
        for p in pages:
            if p["L"] and p["H"] and p["lines"]:
                groups[(p["L"], p["H"])].append(p)
        size = {g: sum(a is not None for p in ps for a in pairs(p["lines"])) for g, ps in groups.items()}
        print("braces", "kept" if keep else "deleted")
        for g in sorted(size):
            print("  group", g, "pages", len(groups[g]), "pairs", size[g])
        big = sorted(g for g in size if size[g] >= 5000)
        n = min(size[g] for g in big)
        rng = random.Random(1)
        for g in big:
            v = [draw(groups[g], n, rng) for _ in range(40)]
            br = random.Random(2)
            boots = [[br.choice(v) for _ in v] for _ in range(10000)]
            out = [g, "n", n, "mean %.6f" % (sum(v) / 40)]
            for q in (0.025, 0.975):
                e = [pct(b, q) for b in boots]
                me = sum(e) / len(e)
                out += ["q%g %.6f se %.6f" % (q, pct(v, q), (sum((a - me) ** 2 for a in e) / len(e)) ** 0.5)]
            mean = sum(v) / 40
            out += ["se_mean %.6f" % ((sum((a - mean) ** 2 for a in v) / 39 / 40) ** 0.5)]
            print(" ", *out)

main()
