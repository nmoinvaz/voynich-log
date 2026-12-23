"""Recount of T328's drawing-gap junction. Usage: t1283_recount.py OUTDIR [NPERM NSAMP]"""
import json, math, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff"
GLYPH = re.compile(r"c[tkpf]h|ch|sh|@\d+;|.")
NPERM = int(sys.argv[2]) if len(sys.argv) > 2 else 200
NSAMP = int(sys.argv[3]) if len(sys.argv) > 3 else 200
NBOOT = 2000


def lines(path):
    page = lang = None
    para = None
    npara = 0
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw.startswith("#"):
            continue
        head = re.match(r"<(f[^.>,]+)>\s*(.*)", raw)
        if head:
            page, para = head.group(1), None
            m = re.search(r"\$L=(\w)", head.group(2))
            lang = m.group(1) if m else None
            continue
        m = re.match(r"<(f[^.>]+)\.[^,>]+,.(\w\w)[^>]*>\s*(.*)", raw)
        if not m or lang not in ("A", "B") or not m.group(2).startswith("P"):
            continue
        text = m.group(3)
        if "<%>" in text or para is None:
            npara += 1
            para = npara
        yield page, lang, para, text
        if "<$>" in text:
            para = None


def words(text):
    """[(glyphs, separator before)] with separator None, 'space', 'gap' or 'other'."""
    text = text.replace("<->", "|").replace("<~>", "~")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}'\s]", "", text)
    out, sep = [], None
    for tok in re.split(r"([.,|~])", text):
        if tok in (".", ","):
            sep = sep or "space"
        elif tok == "|":
            sep = "gap"
        elif tok == "~":
            sep = "other" if sep != "gap" else sep
        elif tok:
            out.append((GLYPH.findall(tok), sep if out else None))
            sep = None
    return out


def pairs(path):
    out = {"gap": [], "space": [], "break": []}
    prev = None
    for page, lang, para, text in lines(path):
        w = words(text)
        if not w:
            continue

        def add(kind, left, right, last):
            a, b = left[-1], right[0]
            if a != "?" and b != "?":
                out[kind].append((a, b, page, last, lang))

        if prev and prev[0] == (page, para):
            add("break", prev[1], w[0][0], len(w) == 1)
        for i in range(1, len(w)):
            kind = w[i][1]
            if kind in ("gap", "space"):
                add(kind, w[i - 1][0], w[i][0], i == len(w) - 1)
        prev = ((page, para), w[-1][0])
    return out


def junction(prs, rng):
    ids = {}
    cells = defaultdict(list)
    for a, b, page, last, _ in prs:
        cells[page, last].append((ids.setdefault(a, len(ids)), ids.setdefault(b, len(ids))))
    k = len(ids)
    groups = [([a * k for a, _ in c], [b for _, b in c]) for c in cells.values()]
    clog = [0.0] + [c * math.log(c) for c in range(1, len(prs) + 1)]

    def stat():
        joint = Counter()
        for left, right in groups:
            joint.update(map(int.__add__, left, right))
        return sum(map(clog.__getitem__, joint.values()))

    obs = stat()
    null = []
    for _ in range(NPERM):
        for _, right in groups:
            if len(right) > 1:
                rng.shuffle(right)
        null.append(stat())
    return obs, null


def zscore(obs, null):
    n = len(null)
    mean = sum(null) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in null) / (n - 1))
    return (obs - mean) / sd


def pct(xs, q):
    s = sorted(xs)
    pos = q * (len(s) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def sd(xs):
    mean = sum(xs) / len(xs)
    return math.sqrt(sum((x - mean) ** 2 for x in xs) / (len(xs) - 1))


def same_oe(prs):
    n = len(prs)
    left = Counter(p[0] for p in prs)
    right = Counter(p[1] for p in prs)
    obs = sum(p[0] == p[1] for p in prs) / n
    return obs / (sum(c * right[g] for g, c in left.items()) / n ** 2)


def recount(name, path):
    p = pairs(path)
    gap = p["gap"]
    gpages = {x[2] for x in gap}
    r = {"gap_pairs": len(gap), "gap_A": sum(x[4] == "A" for x in gap),
         "gap_B": sum(x[4] == "B" for x in gap), "gap_pages": len(gpages),
         "space_pairs": len(p["space"]), "break_pairs": len(p["break"]),
         "gap_oe": same_oe(gap), "space_oe": same_oe([x for x in p["space"] if x[2] in gpages])}
    obs, null = junction(gap, random.Random(f"{name}-gap"))
    r["gap_z"] = zscore(obs, null)
    boot = random.Random(f"{name}-gap-boot")
    r["gap_z_se"] = sd([zscore(obs, boot.choices(null, k=len(null))) for _ in range(NBOOT)])
    need = Counter((x[2], x[3]) for x in gap)
    for kind in ("space", "break"):
        pool = defaultdict(list)
        for x in p[kind]:
            pool[x[2], x[3]].append(x)
        rng = random.Random(f"{name}-{kind}")
        zs, oes = [], []
        for _ in range(NSAMP):
            sample = []
            for cell, n in need.items():
                have = pool.get(cell, [])
                sample += rng.sample(have, min(n, len(have)))
            zs.append(zscore(*junction(sample, rng)))
            oes.append(same_oe(sample))
        r[kind + "_sample_size"] = len(sample)
        r[kind + "_sample_oe"] = sum(oes) / len(oes)
        boot = random.Random(f"{name}-{kind}-boot")
        res = [boot.choices(zs, k=len(zs)) for _ in range(NBOOT)]
        for label, q in (("p5", 0.05), ("median", 0.5), ("p95", 0.95)):
            r[f"{kind}_{label}"] = pct(zs, q)
            r[f"{kind}_{label}_se"] = sd([pct(s, q) for s in res])
    r["control_pass"] = r["space_p5"] > r["break_p95"]
    if r["gap_z"] >= r["space_p5"] and r["gap_z"] > r["break_p95"]:
        r["verdict"] = "supported"
    elif r["gap_z"] <= r["break_p95"] and r["gap_z"] < r["space_p5"]:
        r["verdict"] = "refuted"
    else:
        r["verdict"] = "undecided"
    return r


out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
result = {n: recount(n, DATA / f) for n, f in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt"))}
text = json.dumps(result, indent=1, sort_keys=True) + "\n"
(out / "counts.json").write_text(text)
print(text)
