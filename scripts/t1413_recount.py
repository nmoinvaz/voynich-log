import re, sys, os, itertools, json, math
from collections import Counter, defaultdict
from operator import mul

PAGE = re.compile(r"^<(f\w+)>\s*<!\s*(.*?)>")
LOC = re.compile(r"^<(f\w+)\.(\d+)[a-z]?,([@+*=\-]?)([A-Z][a-z0-9]?)>\s*(.*)$")


def pages(path):
    cur = None
    out = []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        m = PAGE.match(line)
        if m:
            tags = dict(t.split("=", 1) for t in m.group(2).split() if "=" in t)
            cur = {"page": m.group(1), "tags": tags, "lines": []}
            out.append(cur)
            continue
        if line.startswith("#") or cur is None:
            continue
        m = LOC.match(line)
        if m:
            cur["lines"].append((m.group(4), m.group(5)))
    return out


def clean(text, brace="keep", at="drop", alt="first", gap="sep"):
    t = re.sub(r"<![^>]*>", "", text)
    t = t.replace("<%>", "").replace("<$>", "")
    t = re.sub(r"<->|<~>", ".", t) if gap == "sep" else re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"<[^>]*>", "", t)
    if alt == "first":
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    if brace == "keep":
        t = re.sub(r"\{([^}]*)\}", r"\1", t)
    else:
        t = re.sub(r"\{[^}]*\}", "", t)
    return t


def words(text, **kw):
    t = clean(text, **{k: v for k, v in kw.items() if k in ("brace", "at", "alt", "gap")})
    ws = [w for w in re.split(r"[.,\s]+", t) if w]
    mode = kw.get("filt", "az")
    if mode == "az":
        ws = [w for w in ws if re.fullmatch(r"[a-z]+", w)]
    elif mode == "all":
        ws = [w for w in ws if w]
    elif mode == "noat":
        ws = [w for w in ws if "@" not in w and "?" not in w]
    return ws


def section_words(pgs, group, ptypes=("P",), **kw):
    acc = defaultdict(list)
    for p in pgs:
        key = group(p)
        if key is None:
            continue
        for ty, txt in p["lines"]:
            if ty[0] in ptypes:
                acc[key].extend(words(txt, **kw))
    return acc


OPTS = {"brace": "delete", "tilde": "join", "sample": "first", "tie": "appear", "lfilter": "reviewed",
        "win": "3", "top": "100", "ctx": "1000", "n": "2500", "norm": "sum", "dist": "l2", "herbA": "25"}

SECTIONS = ["Herbal A", "Herbal B", "Bathing B", "Pharma A", "Stars B"]


def read_text(t, o):
    t = re.sub(r"<![^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = t.replace("<->", ".")
    if o["tilde"] == "split":
        t = t.replace("<~>", ".")
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\{([^}]*)\}", r"\1", t) if o["brace"] == "keep" else re.sub(r"\{[^}]*\}", "", t)
    t = t.replace(",", ".")
    return [w for w in re.split(r"[.\s]+", t) if re.fullmatch(r"[a-z]+", w)]


def section_of(n, lang, o):
    hA = int(o["herbA"])
    if n <= hA and lang == "A":
        return "Herbal A"
    if 26 <= n <= 57 and lang == "B":
        return "Herbal B"
    if 75 <= n <= 84 and (o["lfilter"] == "reviewed" or lang == "B"):
        return "Bathing B"
    if 87 <= n <= 102 and lang == "A":
        return "Pharma A"
    if n >= 103 and (o["lfilter"] == "reviewed" or lang == "B"):
        return "Stars B"
    return None


def build_sections(path, o):
    pgs = [p for p in pages(path) if re.match(r"f\d+[rv]\d?$", p["page"])]
    nP = 0
    sec = {k: [] for k in SECTIONS}
    for p in pgs:
        n = int(re.match(r"f(\d+)", p["page"]).group(1))
        k = section_of(n, p["tags"].get("$L"), o)
        for ty, txt in p["lines"]:
            if ty[0] != "P":
                continue
            nP += 1
            if k:
                sec[k].extend(read_text(txt, o))
    assert nP > 3000, nP
    return sec


def jacobi(a):
    n = len(a)
    a = [row[:] for row in a]
    for _ in range(100):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        if off < 1e-26:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if a[p][q] == 0.0:
                    continue
                th = (a[q][q] - a[p][p]) / (2 * a[p][q])
                t = (1.0 if th >= 0 else -1.0) / (abs(th) + math.sqrt(th * th + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                for k in range(n):
                    x, y = a[k][p], a[k][q]
                    a[k][p] = c * x - s * y
                    a[k][q] = s * x + c * y
                for k in range(n):
                    x, y = a[p][k], a[q][k]
                    a[p][k] = c * x - s * y
                    a[q][k] = s * x + c * y
    return [a[i][i] for i in range(n)]


def rank(words, k, o):
    c = Counter(words)
    if o["tie"] == "alpha":
        return [w for w, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:k]]
    return [w for w, _ in sorted(c.items(), key=lambda kv: -kv[1])[:k]]


def spectrum(words, o):
    top, ctx, win = int(o["top"]), int(o["ctx"]), int(o["win"])
    tl, cl = rank(words, top, o), rank(words, ctx, o)
    ti = {w: i for i, w in enumerate(tl)}
    ci = {w: i for i, w in enumerate(cl)}
    M = [[0.0] * len(cl) for _ in tl]
    nw = len(words)
    for i, w in enumerate(words):
        if w not in ti:
            continue
        row = M[ti[w]]
        for j in range(max(0, i - win), min(nw, i + win + 1)):
            if j != i and words[j] in ci:
                row[ci[words[j]]] += 1
    rs = [sum(r) for r in M]
    cs = [sum(M[i][j] for i in range(len(tl))) for j in range(len(cl))]
    tot = sum(rs)
    P = []
    for i in range(len(tl)):
        pr = rs[i] / tot
        row = []
        for j in range(len(cl)):
            m = M[i][j]
            pc = cs[j] / tot
            v = 0.0
            if m > 0 and pr * pc > 0:
                v = max(math.log((m / tot) / (pr * pc)), 0.0)
            row.append(v)
        nrm = math.sqrt(sum(x * x for x in row)) + 1e-12
        P.append([x / nrm for x in row])
    G = [[sum(map(mul, P[i], P[j])) for j in range(len(P))] for i in range(len(P))]
    for i in range(len(P)):
        for j in range(i):
            G[i][j] = G[j][i]
    ev = sorted(jacobi(G), reverse=True)
    if o["norm"] == "sum":
        t = sum(ev)
        ev = [x / t for x in ev]
    return ev


def dist(a, b, o):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def run(path, o):
    sec = build_sections(path, o)
    N = int(o["n"])
    counts = {k: len(sec[k]) for k in SECTIONS}
    use = [k for k in SECTIONS if counts[k] >= 2500]
    samp = {}
    for k in use:
        v = sec[k]
        samp[k] = v[:N] if o["sample"] == "first" else v[-N:] if o["sample"] == "last" else v
    spec = {k: spectrum(samp[k], o) for k in use}
    pairs = {}
    for a, b in itertools.combinations(use, 2):
        pairs[f"{a} / {b}"] = dist(spec[a], spec[b], o)
    return {"counts": counts, "sections_used": use, "dist": pairs}


def table(res):
    lines = ["Voynich sections with >= 2,500 words: " + ", ".join(f"{k} ({res['counts'][k]:,})" for k in res["sections_used"]),
             "| Pair | Distance |", "|---|---:|"]
    for k, v in sorted(res["dist"].items(), key=lambda x: x[1]):
        lines.append(f"| Voynich {k} | {v:.4f} |")
    return "\n".join(lines) + "\n"


def parse_opts(argv):
    o = dict(OPTS)
    rest = []
    it = iter(argv)
    for a in it:
        if a == "--set":
            k, v = next(it).split("=", 1)
            assert k in o, k
            o[k] = v
        else:
            rest.append(a)
    return o, rest


if __name__ == "__main__":
    o, rest = parse_opts(sys.argv[1:])
    dl, out = rest
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass
    res = run(os.path.join(dl, "ivtff", "ZL3b-n.txt"), o)
    res["opts"] = o
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "recount.json"), "w", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(os.path.join(out, "recount.md"), "w", newline="\n") as f:
        f.write(table(res))
    print(table(res))
