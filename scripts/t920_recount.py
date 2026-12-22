"""T920: independent recount of T895 (neighbor likeness with frequency held). Standard library only.

usage: t920_recount.py DATA_DIR OUT_DIR [--draws=N] [--unstated=KEY=VAL]
Reads results/t895/{results,reader}.csv only to compare.
"""
import csv
import hashlib
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict

HASHES = {
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
}
OPT = {"near": "draw", "drop": "join", "single": "first", "strata": "all", "corr": "all",
       "gallows": "set", "band": "all", "p": "plus", "edit": "glyph", "suffix": "all"}
LOCUS = re.compile(r"^<(?P<page>[^.>,]+)\.(?P<num>[0-9]+)(?P<sfx>[^,>]*),(?P<mark>.)(?P<type>.)(?P<tr>.)>\s*(?P<text>.*)$")
PAGEH = re.compile(r"^<(?P<page>f[^>.,\s]+)>\s+<!(?P<meta>.*)>")
ALT = re.compile(r"\[([^\[\]:]*):([^\[\]]*)\]")
GLYPH = re.compile(r"ch|sh|.")
READINGS = ("ZL3b", "IT2a")
ARMS = ("length", "first", "last", "gallows")
BAR = {"length": .02, "first": .05, "last": .05, "gallows": .05}


def read_lines(path):
    with open(path, "r", encoding="latin-1", newline="") as fh:
        data = fh.read()
    return data.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def load(path):
    pages, cur = {}, None
    for ln, line in enumerate(read_lines(path), 1):
        if not line or line.startswith("#"):
            continue
        m = PAGEH.match(line)
        if m:
            lm = re.search(r"\$L=(\S)", m.group("meta"))
            cur = m.group("page")
            pages[cur] = dict(L=lm.group(1) if lm else None, lines=[])
            continue
        m = LOCUS.match(line)
        if not m or cur is None or m.group("page") != cur or m.group("type") != "P":
            continue
        if m.group("sfx") and OPT["suffix"] == "drop":
            continue
        pages[cur]["lines"].append((ln, m.group("text")))
    return pages


def tokens_of(text):
    """(tokens, cut_before): cut_before[i] is true when a dropped token lies just before token i."""
    t = re.sub(r"<![^>]*>", "", text)
    t = re.sub(r"<@[^>]*>", "", t).replace("<%>", "").replace("<$>", "")
    while True:
        new = ALT.sub(lambda m: m.group(1), t)
        if new == t:
            break
        t = new
    t = t.replace("{", "").replace("}", "")
    t = t.replace("<->", " ").replace("<~>", " ")
    t = re.sub(r"<[^>]*>", "", t)
    t = t.replace(",", " ").replace(".", " ")
    toks, cut, pend = [], [], False
    for w in t.split():
        if re.fullmatch(r"[a-z]+", w):
            toks.append(w)
            cut.append(pend)
            pend = False
        else:
            pend = True
    return toks, cut


def lev1(a, b):
    """True when the sequences are equal or one edit apart."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    i = 0
    while i < la and i < lb and a[i] == b[i]:
        i += 1
    if la == lb:
        return a[i + 1:] == b[i + 1:]
    if la < lb:
        a, b = b, a
    return a[:i] + a[i + 1:] == b


def build(pages):
    """Slots and their facts for one reading."""
    words, page_of, pos_of, lang_of, line_of, ln_of = [], [], [], [], [], []
    pair_idx, pair_cut = [], []
    nlines = 0
    npages = 0
    for pg in sorted(pages):
        d = pages[pg]
        if pg == "fRos" or d["L"] not in ("A", "B"):
            continue
        npages += 1
        for ln, text in d["lines"]:
            toks, cut = tokens_of(text)
            if not toks:
                continue
            nlines += 1
            base = len(words)
            n = len(toks)
            for i, w in enumerate(toks):
                words.append(w)
                page_of.append(pg)
                lang_of.append(d["L"])
                line_of.append(nlines)
                ln_of.append(ln)
                if n == 1:
                    pos = "first" if OPT["single"] == "first" else "last"
                else:
                    pos = "first" if i == 0 else ("last" if i == n - 1 else "mid")
                pos_of.append((pos, n))
            for i in range(n - 1):
                pair_idx.append(base + i)
                pair_cut.append(cut[i + 1])
    return dict(words=words, page=page_of, pos=pos_of, lang=lang_of, line=line_of, ln=ln_of,
                pairs=pair_idx, cut=pair_cut, npages=npages, nlines=nlines)


def gallows_mask(word, glyphs):
    m = 0
    for g in glyphs:
        if g in ("p", "f"):
            m |= 1
        elif g == "t":
            m |= 2
        elif g == "k":
            m |= 4
        if OPT["gallows"] == "first" and m:
            break
    return m


def prepare(b):
    words = b["words"]
    n = len(words)
    types = {}
    base = []
    for w in words:
        base.append(types.setdefault(w, len(types)))
    names = [None] * len(types)
    for w, i in types.items():
        names[i] = w
    glyphs = [GLYPH.findall(w) for w in names]
    seqs = glyphs if OPT["edit"] == "glyph" else names
    # slots in lines of two or more words
    multi = [pos[1] >= 2 for pos in b["pos"]]
    cnt = Counter()
    for i in range(n):
        if OPT["band"] == "all" or multi[i]:
            cnt[(b["lang"][i], base[i])] += 1
    groups = defaultdict(list)
    for i in range(n):
        if OPT["strata"] == "multi" and not multi[i]:
            continue
        band = cnt[(b["lang"][i], base[i])].bit_length()
        groups[(b["page"][i], band, b["pos"][i][0])].append(i)
    gl = sorted(groups.items())
    pairs = [i for i, c in zip(b["pairs"], b["cut"]) if not (OPT["drop"] == "cut" and c)]
    return dict(base=base, names=names, seqs=seqs, groups=[g for _, g in gl],
                nstrata=len(groups), nstrata1=sum(1 for g in groups.values() if len(g) == 1), pairs=pairs,
                length=[len(g) for g in glyphs], first=[g[0] for g in glyphs], last=[g[-1] for g in glyphs],
                gk=[gallows_mask(w, g) for w, g in zip(names, glyphs)])


def make_stat(pr):
    seqs, length, first, last, gk = pr["seqs"], pr["length"], pr["first"], pr["last"], pr["gk"]
    pairs = pr["pairs"]
    nt = len(seqs)
    near_cache = {}
    token_moments = OPT["corr"] == "token"
    gm = sum(length[t] for t in pr["base"]) / len(pr["base"])
    gv = sum((length[t] - gm) ** 2 for t in pr["base"]) / len(pr["base"])

    def is_near(a, b):
        k = a * nt + b
        v = near_cache.get(k)
        if v is None:
            v = lev1(seqs[a], seqs[b])
            near_cache[k] = v
        return v

    def stat(cur, mask=None):
        n = sx = sy = sxx = syy = sxy = nf = nl = ng = 0
        for i in (pairs if mask is None else mask):
            a, b = cur[i], cur[i + 1]
            if mask is None and (a == b or is_near(a, b)):
                continue
            n += 1
            x, y = length[a], length[b]
            sx += x
            sy += y
            sxx += x * x
            syy += y * y
            sxy += x * y
            if first[a] == first[b]:
                nf += 1
            if last[a] == last[b]:
                nl += 1
            if gk[a] & gk[b]:
                ng += 1
        if OPT["corr"] == "all":
            r = ((sxy - gm * (sx + sy)) / n + gm * gm) / gv
        elif token_moments:
            m = (sx + sy) / (2 * n)
            v = (sxx + syy) / (2 * n) - m * m
            r = (sxy / n - m * m) / v
        else:
            cov = sxy / n - (sx / n) * (sy / n)
            vx = sxx / n - (sx / n) ** 2
            vy = syy / n - (sy / n) ** 2
            r = cov / math.sqrt(vx * vy)
        return n, (r, nf / n, nl / n, ng / n)

    return stat


def run_reading(rd, b, draws):
    pr = prepare(b)
    stat = make_stat(pr)
    base = pr["base"]
    n_all, obs = stat(base)
    mask = None
    if OPT["near"] == "slots":
        nt = len(pr["seqs"])
        mask = []
        cache = {}
        for i in pr["pairs"]:
            a, c = base[i], base[i + 1]
            if a == c:
                continue
            k = a * nt + c
            v = cache.get(k)
            if v is None:
                v = lev1(pr["seqs"][a], pr["seqs"][c])
                cache[k] = v
            if not v:
                mask.append(i)
    rnd = random.Random(f"920:{rd}")
    cur = list(base)
    groups = [g for g in pr["groups"] if len(g) > 1]
    sums = [0.0] * 4
    sq = [0.0] * 4
    ge = [0] * 4
    vals_all = []
    for _ in range(draws):
        for g in groups:
            sub = [base[i] for i in g]
            rnd.shuffle(sub)
            for i, v in zip(g, sub):
                cur[i] = v
        _, st = stat(cur, mask)
        for k in range(4):
            v = st[k]
            sums[k] += v
            sq[k] += v * v
            if v >= obs[k] - 1e-12:
                ge[k] += 1
    if mask is not None:
        n_all, obs = stat(base, mask)
    rows = []
    for k, arm in enumerate(ARMS):
        mean = sums[k] / draws
        sd = math.sqrt(max(sq[k] / draws - mean * mean, 0.0) * draws / (draws - 1))
        if arm == "length":
            excess, nsd = obs[k] - mean, sd
        else:
            excess, nsd = obs[k] / mean - 1, sd / mean
        p = (1 + ge[k]) / (1 + draws) if OPT["p"] == "plus" else ge[k] / draws
        rows.append(dict(reading=rd, arm=arm, pairs=n_all, dropped=len(pr["pairs"]) - n_all, observed=obs[k],
                         null_mean=mean, excess=excess, null_sd=nsd, upper=excess + 1.645 * nsd, p=p,
                         bar=BAR[arm]))
    reader = dict(reading=rd, pages=b["npages"], lines=b["nlines"], tokens=len(b["words"]),
                  pairs=len(b["pairs"]), strata=pr["nstrata"], strata1=pr["nstrata1"])
    return rows, reader


def sgn(x, d=4):
    return f"{x:+.{d}f}"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    draws = 10000
    for a in sys.argv[1:]:
        if a.startswith("--unstated="):
            k, v = a[len("--unstated="):].split("=", 1)
            assert k in OPT, k
            OPT[k] = v
        elif a.startswith("--draws="):
            draws = int(a[len("--draws="):])
    data, out = args[0], args[1]
    os.makedirs(out, exist_ok=True)
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    ref = os.path.join(root, "results", "t895")
    checks = []

    def chk(name, ok, detail=""):
        checks.append((name, "pass" if ok else "FAIL", detail))

    allrows, readers = [], {}
    for rd in READINGS:
        p = os.path.join(data, "ivtff", rd + "-n.txt")
        with open(p, "rb") as fh:
            h = hashlib.sha256(fh.read()).hexdigest()
        chk(f"sha256 {rd}-n.txt", h == HASHES[rd + "-n.txt"], h)
        b = build(load(p))
        rows, reader = run_reading(rd, b, draws)
        allrows += rows
        readers[rd] = reader

    calls = {}
    for arm in ARMS:
        rs = [r for r in allrows if r["arm"] == arm]
        if all(r["excess"] >= r["bar"] and r["p"] <= .001 for r in rs):
            c = "supported"
        elif all(r["upper"] < r["bar"] for r in rs):
            c = "refuted"
        else:
            c = "undecided"
        calls[arm] = c
        for r in rs:
            r["call"] = c

    with open(os.path.join(out, "score.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow("reading,arm,pairs,pairs_dropped,observed,null_mean,excess,null_sd,upper,p,bar,call".split(","))
        for r in allrows:
            w.writerow([r["reading"], r["arm"], r["pairs"], r["dropped"], f"{r['observed']:.5f}",
                        f"{r['null_mean']:.5f}", sgn(r["excess"]), f"{r['null_sd']:.4f}", sgn(r["upper"]),
                        f"{r['p']:.5f}", r["bar"], r["call"]])
    with open(os.path.join(out, "reader.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow("reading,pages,lines,tokens,in_line_pairs,strata,strata_of_one".split(","))
        for rd in READINGS:
            x = readers[rd]
            w.writerow([rd, x["pages"], x["lines"], x["tokens"], x["pairs"], x["strata"], x["strata1"]])

    D = draws
    with open(os.path.join(ref, "reader.csv"), newline="") as fh:
        for q in csv.DictReader(fh):
            x = readers[q["reading"]]
            for a, b_ in (("pages", "pages"), ("lines", "lines"), ("tokens", "tokens"),
                          ("in_line_pairs", "pairs"), ("strata", "strata"), ("strata_of_one", "strata1")):
                chk(f"reader {q['reading']} {a}", x[b_] == int(q[a]), f"here {x[b_]} t895 {q[a]}")
    with open(os.path.join(ref, "results.csv"), newline="") as fh:
        for q in csv.DictReader(fh):
            r = next(r for r in allrows if r["reading"] == q["reading"] and r["arm"] == q["arm"])
            nm = f"{q['reading']} {q['arm']}"
            chk(f"{nm} pairs", r["pairs"] == int(q["pairs"]), f"here {r['pairs']} t895 {q['pairs']}")
            chk(f"{nm} pairs_dropped", r["dropped"] == int(q["pairs_dropped"]),
                f"here {r['dropped']} t895 {q['pairs_dropped']}")
            chk(f"{nm} observed", abs(r["observed"] - float(q["observed"])) <= 6e-6,
                f"here {r['observed']:.5f} t895 {q['observed']}")
            sd = float(q["null_sd"])
            tol = .0005 + 3 * sd * math.sqrt(1 / D + 1 / 10000)
            for col in ("null_mean", "excess", "upper"):
                t = tol * (r["null_mean"] if col == "null_mean" and r["arm"] != "length" else 1)
                chk(f"{nm} {col}", abs(r[col] - float(q[col])) <= max(t, 5e-5),
                    f"here {r[col]:.5f} t895 {q[col]} tol {tol:.5f}")
            chk(f"{nm} null_sd", abs(r["null_sd"] - sd) <= .1 * sd + .0002, f"here {r['null_sd']:.4f} t895 {q['null_sd']}")
            p0 = float(q["p"])
            ptol = 3 * math.sqrt(p0 * (1 - p0) / D + p0 * (1 - p0) / 10000) + 2 / D
            chk(f"{nm} p", abs(r["p"] - p0) <= ptol, f"here {r['p']:.5f} t895 {q['p']} tol {ptol:.5f}")
            chk(f"{nm} call", r["call"] == q["call"], f"here {r['call']} t895 {q['call']}")

    with open(os.path.join(out, "checks.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["check", "result", "detail"])
        w.writerows(checks)
    print(f"{len(checks)} checks, {sum(1 for c in checks if c[1] == 'FAIL')} fail; draws {draws};", OPT)


main()
