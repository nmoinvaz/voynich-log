import math, random, re, sys
from pathlib import Path

DATA = Path(sys.argv[1]) / "ivtff"

def clean(s):
    s = re.sub(r"<[-~]>", ".", s)
    s = re.sub(r"<[^>]*>", "", s)
    s = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", s)
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"@\d+;", "@", s)
    return [w for w in re.split(r"[.,\s]+", s) if w]

def lines(name):
    page = sect = None
    para = []
    for raw in (DATA / name).read_text(encoding="latin-1").splitlines():
        m = re.match(r"<(f\w+)>\s", raw)
        if m:
            page = m[1]
            s = re.search(r"\$L=(\w)", raw)
            sect = s[1] if s else None
            continue
        m = re.match(r"<f\w+\.\w+,(.)(\w)\w?[^>]*>\s+(.*)", raw)
        if not m or m[2] != "P":
            continue
        text = m[3]
        if "<%>" in text:
            para = []
        para.append((page, sect, clean(text)))
        if "<$>" in text:
            for row in para[1:-1]:
                yield row
            para = []

def pstd(v):
    m = sum(v) / len(v)
    return math.sqrt(sum((a - m) ** 2 for a in v) / len(v))

def slope(xs, ys):
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    return sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)

def boot(pages, values):
    by = {}
    for p, v in zip(pages, values):
        s = by.setdefault(p, [0.0, 0])
        s[0] += v
        s[1] += 1
    stats = list(by.values())
    rng = random.Random(663)
    out = []
    for _ in range(2000):
        pick = rng.choices(stats, k=len(stats))
        out.append(sum(a for a, _ in pick) / sum(b for _, b in pick))
    out.sort()
    return out[49], out[1949], pstd(out)

for name in ("ZL3b-n.txt", "IT2a-n.txt", "GC2a-n.txt"):
    rows = list(lines(name))
    for sec in "AB":
        el = []
        for page, s, words in rows:
            if s != sec or not words or "?" in words[0]:
                continue
            L = [len(w) for w in words if "?" not in w]
            if len(L) >= 6:
                el.append((page, L))
        sd = pstd([a for _, L in el for a in L])
        pages = [p for p, _ in el]
        inner = [[a / sd for a in L[1:-1]] for _, L in el]
        xs = [[i / (len(v) - 1) for i in range(len(v))] for v in inner]
        N = len(el)
        sl = [slope(x, v) for x, v in zip(xs, inner)]
        mean = sum(sl) / N
        low, high, bsd = boot(pages, sl)
        null = math.sqrt(sum(12 * pstd(v) ** 2 / (len(v) + 1) for v in inner)) / N
        thirds = []
        for keep in (lambda a: a <= 1 / 3 + 1e-12, lambda a: a >= 2 / 3 - 1e-12):
            t = []
            for x, v in zip(xs, inner):
                pair = [(a, b) for a, b in zip(x, v) if keep(a)]
                t.append(slope(*zip(*pair)))
            thirds.append((sum(t) / N, *boot(pages, t)[:2]))
        print(f"{name[:4]}-{sec} pages={len(set(pages))} lines={N} mean={mean:+.6f} low={low:+.6f} high={high:+.6f}"
              f" bootsd={bsd:.6f} null={null:.7f} ratio={mean / null:+.4f}"
              + "".join(f" third=({m:+.6f},{a:+.6f},{b:+.6f})" for m, a, b in thirds), flush=True)
