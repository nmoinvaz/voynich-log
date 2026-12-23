"""Seven-pair line-opening counts per quire, with power gate, trend and heterogeneity.

Usage: t1327_recount.py blind|reviewed OUTFILE
"""
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = Path.home() / "Source/voynich-log/dl/ivtff"
PAIRS = ["y>o", "y>d", "o>q", "d>q", "s>q", "q>ch", "q>sh"]
CLASSES = ["q", "ch", "sh", "o", "d", "y", "s", "-"]
K = len(CLASSES)
HIT = [0] * (K * K)
for p in PAIRS:
    a, b = p.split(">")
    HIT[CLASSES.index(a) * K + CLASSES.index(b)] = 1
NULL, BOOT, HSIM = 10000, 2000, 10000


def opening(text):
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "").lstrip(" .,").lower()
    for c in ("ch", "sh"):
        if text.startswith(c):
            return CLASSES.index(c)
    return CLASSES.index(text[0]) if text[:1] in ("q", "o", "d", "y", "s") else K - 1


def clean_opening(text):
    """Opening of the first word that is wholly a-z, or None when the line has no such word."""
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
    for word in text.split("."):
        if re.fullmatch(r"[a-z]+", word):
            return opening(word)
    return None


def load(name, conv=frozenset()):
    """Pages in file order: (page, header variables, paragraphs of opening classes).

    conv holds the reviewed code's conventions.
    """
    pages, cur, par = [], None, None
    for line in (DATA / name).read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"<(f[^.>,]+)>\s*(.*)$", line)
        if m:
            cur = (m[1], dict(re.findall(r"\$(\w)=(\S+?)(?=[\s>])", m[2])), [])
            pages.append(cur)
            par = None
            continue
        m = re.match(r"<f[^>]*,(.)(\w)(\w)>\s*(.*)$", line)
        if not m or m[2] != "P":
            continue
        text = m[4]
        if "fros" in conv and not re.fullmatch(r"f\d+[rv]\d?", cur[0]):
            continue
        if "lang" in conv and cur[1].get("L") not in ("A", "B"):
            continue
        first = clean_opening(text) if "words" in conv else opening(text)
        if first is None:
            continue
        start = "<%>" in text or ("starts" in conv and m[1] == "@")
        if par is None or start:
            par = []
            cur[2].append(par)
        par.append(first)
        if "<$>" in text and "starts" not in conv:
            par = None
    return pages


def total(seq):
    return sum(HIT[a * K + b] for a, b in zip(seq, seq[1:]))


def exact(pars, hit):
    e = 0.0
    for p in pars:
        n = len(p)
        mid = range(2, n - 1)
        m = len(mid)
        for i in range(n - 1):
            a_mid, b_mid = i in mid, i + 1 in mid
            if a_mid and b_mid:
                if m > 1:
                    e += sum(hit(p[x], p[y]) for x in mid for y in mid if x != y) / (m * (m - 1))
            elif a_mid:
                e += sum(hit(p[x], p[i + 1]) for x in mid) / m
            elif b_mid:
                e += sum(hit(p[i], p[y]) for y in mid) / m
            else:
                e += hit(p[i], p[i + 1])
    return e


def any_hit(a, b):
    return HIT[a * K + b]


class Shuffler:
    def __init__(self, pars):
        self.moving = [p for p in pars if len(p) >= 5]
        self.still = sum(total(p) for p in pars if len(p) < 5)

    def draw(self, rng):
        out, t = [], self.still
        for p in self.moving:
            mid = p[2:-1]
            rng.shuffle(mid)
            q = p[:2] + mid + p[-1:]
            out.append(q)
            t += total(q)
        return out, t

    def plant_rising(self, rng, target):
        """Only swaps that raise the total without passing the target."""
        pars, t = self.draw(rng)
        cache = {}
        while t < target:
            cand = []
            for k, p in enumerate(pars):
                if k not in cache:
                    base = total(p)
                    cache[k] = []
                    for i in range(2, len(p) - 2):
                        for j in range(i + 1, len(p) - 1):
                            if p[i] == p[j]:
                                continue
                            q = p[:]
                            q[i], q[j] = q[j], q[i]
                            g = total(q) - base
                            if g > 0:
                                cache[k].append((q, g))
                cand += [(k, q, g) for q, g in cache[k] if g <= target - t]
            if not cand:
                break
            k, q, g = cand[rng.randrange(len(cand))]
            pars[k] = q
            cache.pop(k)
            t += g
        return t

    def plant(self, rng, target):
        pars, t = self.draw(rng)
        tots = [total(p) for p in pars]
        tries = 0
        while t < target and tries < 100000 and pars:
            tries += 1
            k = rng.randrange(len(pars))
            p = pars[k]
            i, j = rng.sample(range(2, len(p) - 1), 2)
            p[i], p[j] = p[j], p[i]
            new = total(p)
            if new >= tots[k]:
                t += new - tots[k]
                tots[k] = new
            else:
                p[i], p[j] = p[j], p[i]
        return t


def cut_of(null):
    srt = sorted(null)
    n = len(srt)
    k = 0
    for t in range(srt[-1] + 2):
        while k < n and srt[k] < t:
            k += 1
        if (n - k + 1) / (n + 1) < 0.05:
            return t


def sd(xs):
    m = sum(xs) / len(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def var(xs):
    return sd(xs) ** 2


def ranks(v):
    order = sorted(v)
    return [order.index(x) + (order.count(x) + 1) / 2 for x in v]


def rho(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sx = sum((a - mx) ** 2 for a in rx)
    sy = sum((b - my) ** 2 for b in ry)
    if not sx or not sy:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / math.sqrt(sx * sy)


def percentile(srt, q):
    pos = q * (len(srt) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(srt) - 1)
    return srt[lo] + (srt[hi] - srt[lo]) * (pos - lo)


def interval(x, y, rng):
    out = []
    n = len(x)
    for _ in range(BOOT):
        idx = [rng.randrange(n) for _ in range(n)]
        r = rho([x[i] for i in idx], [y[i] for i in idx])
        if r is not None:
            out.append(r)
    out.sort()
    return [percentile(out, 0.025), percentile(out, 0.975)]


def hstat(o, e, v):
    r = sum(o) / sum(e)
    return sum((a - r * b) ** 2 / c for a, b, c in zip(o, e, v))


def trend(reading, hand, rows):
    qn = [r["quire_number"] for r in rows]
    fo = [r["folio_order"] for r in rows]
    o = [r["O"] for r in rows]
    e = [r["E"] for r in rows]
    nulls = [r["_null"] for r in rows]
    out = {"quires": [r["quire"] for r in rows], "testable": len(rows)}
    if not rows:
        return out
    out["pooled"] = sum(o) / sum(e)
    if len(rows) < 2:
        return out
    y = [math.log(a / b) for a, b in zip(o, e)]
    for name, x in (("number", qn), ("folio", fo)):
        out["rho_" + name] = rho(x, y)
        out["ci_" + name] = interval(x, y, random.Random(f"t1327|{reading}|{hand}|boot"))
        reps = [interval(x, y, random.Random(f"t1327|{reading}|{hand}|boot|{i}")) for i in range(30)]
        out["ci_" + name + "_se"] = [sd([r[0] for r in reps]), sd([r[1] for r in reps])]
    v = [var(n) for n in nulls]
    h = hstat(o, e, v)
    out["H"] = h
    rng = random.Random(f"t1327|{reading}|{hand}|hrep")
    out["H_se"] = sd([hstat(o, e, [var(rng.choices(n, k=len(n))) for n in nulls]) for _ in range(100)])
    rng = random.Random(f"t1327|{reading}|{hand}|hsim")
    r = sum(o) / sum(e)
    ge = 0
    for _ in range(HSIM):
        sim = [r * b + (rng.choice(n) - b) for b, n in zip(e, nulls)]
        ge += hstat(sim, e, v) >= h
    out["H_p"] = ge / HSIM
    if len(rows) >= 4:
        lo, hi = out["ci_number"]
        out["call"] = "drift" if lo > 0 or hi < 0 else "level" if out["H_p"] > 0.2 else "mixed"
    return out


def run(reading, pages, quire_of, ratio, conv, zl_order):
    groups = {}
    for ordinal, (page, head, pars) in enumerate(pages, 1):
        hand = head.get("H")
        if hand not in ("1", "2", "3") or (hand == "1" and head.get("I") != "H"):
            continue
        q = quire_of[page]
        g = groups.setdefault((hand, q), {"pars": [], "first": zl_order[page] - 1 if "folio" in conv else ordinal})
        g["pars"] += pars
    rows = []
    for (hand, q), g in sorted(groups.items()):
        pars = g["pars"]
        lines = sum(map(len, pars))
        row = {"hand": hand, "quire": q, "quire_number": ord(q) - 64, "folio_order": g["first"],
               "paragraphs": len(pars), "lines": lines,
               "gated": len(pars) >= 20 and lines >= 50}
        rows.append(row)
        if not row["gated"]:
            continue
        key = f"t1327|{reading}|{hand}|{q}|"
        sh = Shuffler(pars)
        rng = random.Random(key + "null")
        null = [sh.draw(rng)[1] for _ in range(NULL)]
        e = exact(pars, any_hit)
        o = sum(map(total, pars))
        cut = cut_of(null)
        target = round(ratio * e)
        rng = random.Random(key + "plant")
        plant = sh.plant_rising if "plant" in conv else sh.plant
        planted = [plant(rng, target) for _ in range(20)]
        rng = random.Random(key + "false")
        false = sum(sh.draw(rng)[1] >= cut for _ in range(20))
        rng = random.Random(key + "cutrep")
        row.update(
            pairs=sum(len(p) - 1 for p in pars), E=e, O=o, OE=o / e,
            p=(sum(n >= o for n in null) + 1) / (NULL + 1),
            planted=target, cut=cut,
            cut_se=sd([cut_of(rng.choices(null, k=NULL)) for _ in range(100)]),
            completed=sum(t >= target for t in planted),
            detected=sum(t >= target and t >= cut for t in planted),
            false=false, _null=null)
        row["testable"] = row["detected"] >= 16
        row["raw_share"] = o / row["pairs"]
        row["expected_share"] = e / row["pairs"]
        row["per_pair"] = {}
        for name in PAIRS:
            a, b = (CLASSES.index(c) for c in name.split(">"))
            hit = lambda x, y, a=a, b=b: int(x == a and y == b)
            po = sum(hit(x, y) for p in pars for x, y in zip(p, p[1:]))
            row["per_pair"][name] = [po, exact(pars, hit)]
        print(reading, hand, q, "done", file=sys.stderr, flush=True)
    trends = {h: trend(reading, h, [r for r in rows if r["hand"] == h and r.get("testable")])
              for h in "123"}
    for r in rows:
        r.pop("_null", None)
    return {"groups": rows, "hands": trends}


ALL = ("words", "lang", "fros", "starts", "plant", "folio")


def recount(conv):
    zl = load("ZL3b-n.txt", conv)
    quire_of = {page: head["Q"] for page, head, _ in zl}
    every = [p for _, _, pars in zl for p in pars]
    pooled_e = exact(every, any_hit)
    out = {"pooled_all_O": sum(map(total, every)), "pooled_all_E": pooled_e, "ratio": 647 / pooled_e}
    order = {page: i for i, page in enumerate(quire_of, 1)}
    out["ZL3b"] = run("ZL3b", zl, quire_of, out["ratio"], conv, order)
    out["IT2a"] = run("IT2a", load("IT2a-n.txt", conv), quire_of, out["ratio"], conv, order)
    return out


def main():
    mode = sys.argv[1]
    conv = frozenset() if mode == "blind" else frozenset(ALL)
    dest = Path(sys.argv[2])
    dest.write_text(json.dumps(recount(conv), indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
