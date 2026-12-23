"""Recount of T328 under the reviewed code's convention, reimplemented here.

Usage: t1283_convention.py OUT.json [OPTION ...]
Each OPTION switches one unstated step back to the blind reading (see OPTIONS).
"""
import json, math, random, re, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff"
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
BLIND_GLYPH = re.compile(r"c[tkpf]h|ch|sh|@\d+;|.")
OPTIONS = ("words", "para", "tilde", "topup", "oe", "sd", "pct")
opt = set(sys.argv[2:])
assert opt <= set(OPTIONS), opt
NPERM = NSAMP = 200
NBOOT = 2000


def lines(path):
    lang, out = {}, []
    for raw in path.read_text(encoding="utf-8").splitlines():
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        t = m[3].replace("<->", ".|.")
        if "tilde" in opt:
            t = t.replace("<~>", ".~.")
        start = "<%>" in t or ("para" not in opt and m[2] == "@")
        end = "<$>" in t
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        t = re.sub(r"[{}]", "", t).replace(",", ".")
        if "words" in opt:
            t = re.sub(r"['\s]", "", t)
        ws, gap_before, gap, barrier = [], [], False, False
        for x in t.split("."):
            if x == "|":
                gap = True
            elif x == "~":
                barrier = True
            elif x:
                if "words" in opt:
                    g = BLIND_GLYPH.findall(x)
                elif re.fullmatch(r"[a-z]+", x):
                    g = GLYPH.findall(x)
                else:
                    continue
                ws.append(g)
                gap_before.append("gap" if gap else "other" if barrier else "space")
                gap = barrier = False
        if ws:
            out.append((m[1], lang[m[1]], ws, gap_before, start, end))
    return out


def pairs(path):
    out = {"gap": [], "space": [], "break": []}

    def add(kind, page, last, a, b, lang):
        if a != "?" and b != "?":
            out[kind].append((a, b, page, last, lang))

    L = lines(path)
    for i, (page, lang, ws, kinds, start, end) in enumerate(L):
        for k in range(1, len(ws)):
            if kinds[k] != "other":
                add(kinds[k], page, k == len(ws) - 1, ws[k - 1][-1], ws[k][0], lang)
        if i + 1 < len(L) and not end and L[i + 1][0] == page and not L[i + 1][4]:
            nxt = L[i + 1][2]
            add("break", page, len(nxt) == 1, ws[-1][-1], nxt[0][0], lang)
    return out


def sd(xs):
    mean = sum(xs) / len(xs)
    n = len(xs) - 1 if "sd" in opt else len(xs)
    return math.sqrt(sum((x - mean) ** 2 for x in xs) / n)


def cells_of(prs):
    by = defaultdict(list)
    for p in prs:
        by[p[2], p[3]].append(p)
    return list(by.values())


def junction(prs, rng):
    ids = {}
    cells = [[(ids.setdefault(p[0], len(ids)), ids.setdefault(p[1], len(ids))) for p in c]
             for c in cells_of(prs)]
    k = len(ids)
    groups = [([a * k for a, _ in c], [b for _, b in c]) for c in cells]
    clog = [0.0] + [c * math.log(c) / len(prs) for c in range(1, len(prs) + 1)]

    def stat():
        joint = Counter()
        for left, right in groups:
            joint.update(map(int.__add__, left, right))
        return sum(map(clog.__getitem__, joint.values()))

    obs = stat()
    null = []
    for _ in range(NPERM):
        for _, right in groups:
            rng.shuffle(right)
        null.append(stat())
    return obs, null


def zscore(obs, null):
    return (obs - sum(null) / len(null)) / sd(null)


def same_oe(prs, rng):
    obs = sum(p[0] == p[1] for p in prs)
    if "oe" in opt:
        right = Counter(p[1] for p in prs)
        return obs / (sum(right[p[0]] for p in prs) / len(prs))
    groups = [([p[0] for p in c], [p[1] for p in c]) for c in cells_of(prs)]
    total = 0
    for _ in range(NPERM):
        for left, right in groups:
            rng.shuffle(right)
            total += sum(map(str.__eq__, left, right))
    return obs / (total / NPERM)


def pct(xs, q):
    s = sorted(xs)
    if "pct" in opt or q == 0.5:
        pos = q * (len(s) - 1)
        lo = int(pos)
        return s[lo] + (s[min(lo + 1, len(s) - 1)] - s[lo]) * (pos - lo)
    return s[min(len(s) - 1, int(q * len(s)))]


def draw(need, pool, rng, tally):
    out = []
    for (page, last), n in sorted(need.items()):
        have = pool.get((page, last), [])
        if "topup" not in opt and not have:
            have = pool.get((page, not last), [])
            tally["other_flag"] += n if have else 0
        if not have:
            continue
        got = rng.sample(have, min(n, len(have)))
        if "topup" not in opt:
            extra = [rng.choice(have) for _ in range(n - len(got))]
            tally["repeats"] += len(extra)
            got += extra
        out += got
    return out


def recount(name, path):
    p = pairs(path)
    gap = p["gap"]
    gpages = {x[2] for x in gap}
    onpage = {k: [x for x in p[k] if x[2] in gpages] for k in ("space", "break")}
    oe_rng = random.Random(f"{name}-oe")
    r = {"gap_pairs": len(gap), "gap_A": sum(x[4] == "A" for x in gap),
         "gap_B": sum(x[4] == "B" for x in gap), "gap_pages": len(gpages),
         "space_pool": len(onpage["space"]), "break_pool": len(onpage["break"]),
         "gap_oe": same_oe(gap, oe_rng), "space_oe": same_oe(onpage["space"], oe_rng),
         "break_oe": same_oe(onpage["break"], oe_rng)}
    obs, null = junction(gap, random.Random(f"{name}-gap"))
    r["gap_z"] = zscore(obs, null)
    boot = random.Random(f"{name}-gap-boot")
    r["gap_z_se"] = statistics.stdev(
        zscore(obs, boot.choices(null, k=len(null))) for _ in range(NBOOT))
    need = Counter((x[2], x[3]) for x in gap)
    for kind in ("space", "break"):
        pool = {(c[0][2], c[0][3]): c for c in cells_of(onpage[kind])}
        rng = random.Random(f"{name}-{kind}")
        tally = Counter()
        zs = []
        for _ in range(NSAMP):
            sample = draw(need, pool, rng, tally)
            zs.append(zscore(*junction(sample, rng)))
        r[kind + "_sample_size"] = len(sample)
        r[kind + "_sample_repeats"] = tally["repeats"] / NSAMP
        r[kind + "_sample_other_flag"] = tally["other_flag"] / NSAMP
        boot = random.Random(f"{name}-{kind}-boot")
        res = [boot.choices(zs, k=len(zs)) for _ in range(NBOOT)]
        for label, q in (("p5", 0.05), ("median", 0.5), ("p95", 0.95)):
            r[f"{kind}_{label}"] = pct(zs, q)
            r[f"{kind}_{label}_se"] = statistics.stdev(pct(s, q) for s in res)
    r["control_pass"] = r["space_p5"] > r["break_p95"]
    z = r["gap_z"]
    if not r["control_pass"]:
        r["verdict"] = "control-failed"
    elif z >= r["space_p5"] and z > r["break_p95"]:
        r["verdict"] = "supported"
    elif z <= r["break_p95"] and z < r["space_p5"]:
        r["verdict"] = "refuted"
    else:
        r["verdict"] = "undecided"
    return r


if __name__ == "__main__":
    result = {n: recount(n, DATA / f) for n, f in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt"))}
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
