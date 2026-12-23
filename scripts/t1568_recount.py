"""T1568: blind recount of T095, T096, T098. Usage: t1568_recount.py DL OUT.json"""
import csv, json, math, random, re, sys
from collections import Counter

DL, OUT = sys.argv[1], sys.argv[2]
SHUF, SEEDS, REDRAW = 200, 20, 200
csv.field_size_limit(10**8)

def mi(pairs):
    n = len(pairs)
    j = Counter(pairs)
    a, b = Counter(), Counter()
    for (x, y), c in j.items():
        a[x] += c
        b[y] += c
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in j.items())

def mean(v):
    return sum(v) / len(v)

def sd(v):
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))

def excess(groups, seed=1):
    """groups: list of groups, each a list of lines, each a list of units"""
    obs = mi([(a[-1], b[0]) for g in groups for l in g for a, b in zip(l, l[1:])])
    rng = random.Random(seed)
    flat = [[u for l in g for u in l] for g in groups]
    null = []
    for _ in range(SHUF):
        pairs = []
        for g, f in zip(groups, flat):
            f = f[:]
            rng.shuffle(f)
            i = 0
            for l in g:
                s = f[i:i + len(l)]
                i += len(l)
                pairs += [(a[-1], b[0]) for a, b in zip(s, s[1:])]
        null.append(mi(pairs))
    within = mi([p for f in flat for u in f for p in zip(u, u[1:])])
    ex = obs - mean(null)
    return {"units": sum(map(len, flat)), "excess": ex, "within": within, "R": ex / within,
            "sd_shuf": sd(null)}

def permnull(pairs, rng):
    a = [p[0] for p in pairs]
    b = [p[1] for p in pairs]
    out = []
    for _ in range(SHUF):
        rng.shuffle(b)
        out.append(mi(list(zip(a, b))))
    return out

def share(brk, pool, seed=1):
    rng = random.Random(seed)
    sub = rng.sample(pool, len(brk))
    ob, on = mi(brk), mi(sub)
    nb, nn = permnull(brk, rng), permnull(sub, rng)
    eb, en = ob - mean(nb), on - mean(nn)
    single = [(ob - x) / (on - y) for x, y in zip(nb, nn)]
    return {"pairs": len(brk), "across": eb, "nobreak": en, "share": 100 * eb / en,
            "sd_shuf": 100 * sd(single)}

def redraw_sd(brk, pool):
    rng = random.Random(7)
    ob = mi(brk)
    eb = ob - mean(permnull(brk, rng))
    vals = []
    for _ in range(REDRAW):
        sub = rng.sample(pool, len(brk))
        b = [p[1] for p in sub]
        null = []
        for _ in range(20):
            rng.shuffle(b)
            null.append(mi([(p[0], y) for p, y in zip(sub, b)]))
        vals.append(100 * eb / (mi(sub) - mean(null)))
    return sd(vals)

# chant
PITCH = "89abcdefghjklmnopqrs"
MAP = {c: c for c in PITCH}
MAP.update({c.upper(): c for c in PITCH if c.isalpha()})
MAP.update({"(": "8", ")": "9"})
SEP = {"word": 3, "syllable": 2, "neume": 1}

def units(vol, k):
    out, brk, bar = [], False, False
    for i, piece in enumerate(re.split("(-{%d,})" % k, vol)):
        if i % 2:
            continue
        u = "".join(MAP.get(c, "") for c in piece)
        brk |= "7" in piece
        bar |= "3" in piece or "4" in piece
        if u:
            out.append((u, brk, bar))
            brk, bar = False, False
    return out

def chant_pool():
    pool = []
    with open(DL + "/cantus/csv/chant.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            v = row["volpiano"]
            if v and len(units(v, 3)) >= 8:
                pool.append(v)
    return pool

def sample(pool, seed):
    order = list(range(len(pool)))
    random.Random(seed).shuffle(order)
    out, n = [], 0
    for i in order:
        out.append(pool[i])
        n += len(units(pool[i], 3))
        if n >= 30000:
            break
    return out

def chant(chants):
    res = {"chants": len(chants)}
    for name, k in SEP.items():
        seqs = [units(v, k) for v in chants]
        r = excess([[[u for u, _, _ in s]] for s in seqs])
        brk, bar, none = [], [], []
        for s in seqs:
            for (a, _, _), (b, x, y) in zip(s, s[1:]):
                p = (a[-1], b[0])
                if x:
                    brk.append(p)
                if y:
                    bar.append(p)
                if not x and not y:
                    none.append(p)
        r["staff"] = share(brk, none)
        r["bar"] = share(bar, none)
        res[name] = r
    return res

# Voynich
def voynich(keep_braces):
    pages, lang = {}, {}
    for line in open(DL + "/ivtff/ZL3b-n.txt", encoding="utf-8", errors="replace"):
        if line.startswith("#"):
            continue
        h = re.match(r"<(f\w+)>\s", line)
        if h:
            m = re.search(r"\$L=(\w)", line)
            lang[h.group(1)] = m.group(1) if m else None
            continue
        m = re.match(r"<(f\w+)\.\w+,([^;>]+)[^>]*>\s+(.*)", line)
        if not m or "P" not in m.group(2):
            continue
        t = m.group(3).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"@\d+;", "", t)
        words = [w for w in (re.sub("[^a-z]", "", x) for x in re.split("[.,]", t)) if w]
        if words:
            pages.setdefault(m.group(1), []).append(words)
    return {l: [v for p, v in pages.items() if lang.get(p) == l] for l in "AB"}

def linetext(groups):
    r = excess(groups)
    within = [(a[-1], b[0]) for g in groups for l in g for a, b in zip(l, l[1:])]
    across = [(a[-1], b[0]) for g in groups for l, m in zip(g, g[1:]) for a, b in [(l[-1], m[0])]]
    r["within_pairs"] = len(within)
    r["line"] = share(across, within)
    r["line"]["sd_redraw"] = redraw_sd(across, within)
    return r

def paged(lines):
    return [lines[i:i + 30] for i in range(0, len(lines), 30)]

def bible(name):
    text = open(DL + "/bible/%s.xml" % name, encoding="utf-8").read()
    words = []
    for seg in re.findall(r"<seg[^>]*>(.*?)</seg>", text, re.S):
        words += re.findall(r"[^\W\d_]+", seg.lower())
        if len(words) >= 30000:
            break
    words = words[:30000]
    return paged([words[i:i + 8] for i in range(0, len(words), 8)])

def timm():
    lines = []
    for line in open(DL + "/timm_gen/repo/executable/generate/generated_text.txt", encoding="utf-8"):
        w = [x for x in (re.sub("[^a-z]", "", y) for y in re.split(r"[\s.,]+", line)) if x]
        if w:
            lines.append(w)
    return paged(lines)

out = {}
for keep, tag in ((False, "voynich"), (True, "voynich_braces_kept")):
    out[tag] = {l: linetext(g) for l, g in voynich(keep).items()}
    print(tag, flush=True)
out["texts"] = {n: linetext(bible(n)) for n in ("Latin", "Italian", "German", "Finnish", "Vietnamese")}
out["texts"]["Timm"] = linetext(timm())
print("texts", flush=True)
pool = chant_pool()
out["pool"] = len(pool)
out["chant"] = []
for s in range(1, SEEDS + 1):
    out["chant"].append(chant(sample(pool, s)))
    print("seed", s, flush=True)
json.dump(out, open(OUT, "w"), indent=1, sort_keys=True)
