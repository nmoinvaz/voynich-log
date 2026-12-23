"""Blind first pass: B stream, 24-word blocks, D(s) and fits."""
import json, math, random, re, statistics, sys
from pathlib import Path

SCALES = [24 * 2**j for j in range(10)]

def load(path, keep_braces):
    words, lang = [], None
    for line in Path(path).read_text(encoding="latin-1").splitlines():
        m = re.match(r"<(f[^.>]+)>\s", line)
        if m:
            found = re.search(r"\$L=(\w)", line)
            lang = found.group(1) if found else None
            continue
        m = re.match(r"<f[^.>]+\.\d+,.(\w)\w*(?:;\w)?>\s+(.*)", line)
        if not m or lang != "B" or m.group(1) != "P" or "<%>" in m.group(2):
            continue
        t = re.sub(r"<![^>]*>|<%>|<\$>", "", m.group(2))
        t = t.replace("<->", ".").replace("<~>", ".")
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"\{[^}]*\}", "", t) if not keep_braces else t.replace("{", "").replace("}", "")
        t = re.sub(r"@\d+;", "#", t)
        words += [w for w in re.split(r"[.,\s]+", t) if w and "?" not in w]
    return words

def features(words):
    n = len(words) // 24 * 24
    cols = []
    for g in "abcdefghijklmnopqrstuvxyz":
        has = [g in w.lower() for w in words[:n]]
        p = sum(has) / n
        if 0.05 <= p <= 0.95:
            expect = 2 * 24 * p * (1 - p) * n / (n - 1)
            cols.append(([sum(has[i:i + 24]) for i in range(0, n, 24)], expect))
    return cols

def curve(cols, seed):
    rng = random.Random(seed)
    nb = len(cols[0][0])
    out = []
    for s in SCALES:
        lag = s // 24
        starts = [rng.randrange(nb - lag) for _ in range(3000)]
        out.append(statistics.median(
            sum((c[i] - c[i + lag]) ** 2 for i in starts) / 3000 / e for c, e in cols))
    return out

def lstsq(rows, y):
    k = len(rows[0])
    m = [[sum(r[i] * r[j] for r in rows) for j in range(k)] + [sum(r[i] * v for r, v in zip(rows, y))]
         for i in range(k)]
    for i in range(k):
        if abs(m[i][i]) < 1e-12:
            return None
        for j in range(i + 1, k):
            f = m[j][i] / m[i][i]
            m[j] = [a - f * b for a, b in zip(m[j], m[i])]
    b = [0.0] * k
    for i in reversed(range(k)):
        b[i] = (m[i][k] - sum(m[i][j] * b[j] for j in range(i + 1, k))) / m[i][i]
    return b, sum((v - sum(x * c for x, c in zip(r, b))) ** 2 for r, v in zip(rows, y))

GRID = [10 ** (1 + i / 20) for i in range(91)]
SAT = [[1 - math.exp(-s / c) for s in SCALES] for c in GRID]

def fits(d):
    x = [math.log10(s) for s in SCALES]
    log = lstsq([[1, v] for v in x], d)
    low = lstsq([[1, v] for v in x[:5]], d[:5])[0][1]
    high = lstsq([[1, v] for v in x[4:]], d[4:])[0][1]
    one = min((lstsq([[1, v] for v in SAT[i]], d)[1], c) for i, c in enumerate(GRID))
    two = []
    for i in range(0, 91):
        for j in range(i + 1, 91):
            fit = lstsq([[1, a, b] for a, b in zip(SAT[i], SAT[j])], d)
            if fit and fit[0][1] >= 0 and fit[0][2] >= 0:
                two.append((fit[1], GRID[i], GRID[j]))
    two = min(two)
    free = log[1] <= 0.5 * one[0] and abs(low - high) <= 0.5 * (low + high) / 2
    return {"slope": log[0][1], "low": low, "high": high, "rss_log": log[1], "rss_one": one[0],
            "c_one": one[1], "c1": two[1], "c2": two[2], "scale_free": free}

if __name__ == "__main__":
    res = {}
    for name, keep in (("braces_deleted", False), ("braces_kept", True)):
        words = load(sys.argv[1], keep)
        cols = features(words)
        d = curve(cols, 275)
        res[name] = {"words": len(words), "blocks": len(words) // 24, "features": len(cols),
                     "D": d, **fits(d)}
    Path(sys.argv[2]).write_text(json.dumps(res, indent=1) + "\n")
