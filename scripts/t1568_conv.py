"""T1568: recount under the reviewed code's conventions.
Usage: t1568_conv.py DL REPO LOGREPO OUTDIR"""
import csv, html, json, math, random, re, sys, unicodedata
from collections import Counter

DL, REPO, LOG, OUT = sys.argv[1:5]
OWN, SEEDS, REDRAW = 200, 20, 200
LANGS = ["Latin", "Italian", "German", "Finnish", "Vietnamese"]
PITCH = "9abcdefghjklmnopqrs"
csv.field_size_limit(10**8)

def mi(pairs):
    n = len(pairs)
    j, a, b = Counter(pairs), Counter(), Counter()
    for (x, y), c in j.items():
        a[x] += c
        b[y] += c
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in j.items())

def mean(v):
    return sum(v) / len(v)

def sd(v):
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))

def edges(pages):
    return [(p[i][-1], p[i + 1][0]) for p in pages for i in range(len(p) - 1)]

def coupling(pages):
    """pages: list of lists of (break mark, unit)"""
    fl = [[u for _, u in p] for p in pages]
    real = mi(edges(fl))
    code = []
    for s in range(5):
        r = random.Random(s)
        code.append(mi(edges([r.sample(p, len(p)) for p in fl])))
    r = random.Random(1000)
    own = [mi(edges([r.sample(p, len(p)) for p in fl])) for _ in range(OWN)]
    within = mi([(x, y) for p in fl for w in p for x, y in zip(w, w[1:])])
    return {"units": sum(map(len, fl)), "within": within, "sd_shuf": sd(own),
            "excess": real - mean(own), "R": (real - mean(own)) / within,
            "excess_code": real - mean(code), "R_code": (real - mean(code)) / within}

def nulls(pairs, seeds):
    ends = [a for a, _ in pairs]
    out = []
    for s in seeds:
        st = [b for _, b in pairs]
        random.Random(s).shuffle(st)
        out.append(mi(list(zip(ends, st))))
    return out

def split(pages, kind):
    wi, ac = [], []
    for p in pages:
        for (_, u0), (b1, u1) in zip(p, p[1:]):
            if b1 in kind:
                ac.append((u0[-1], u1[0]))
            elif b1 == "":
                wi.append((u0[-1], u1[0]))
    return wi, ac

def retention(pages, kind, redraw):
    wi, ac = split(pages, kind)
    if len(ac) < 200:
        return None
    sub = random.Random(1).sample(wi, min(len(ac), len(wi)))
    ob, on = mi(ac), mi(sub)
    code = (ob - mean(nulls(ac, range(5)))) / (on - mean(nulls(sub, range(5))))
    nb, nn = nulls(ac, range(1000, 1000 + OWN)), nulls(sub, range(2000, 2000 + OWN))
    eb = ob - mean(nb)
    res = {"pairs": len(ac), "share": 100 * eb / (on - mean(nn)), "share_code": 100 * code,
           "sd_shuf": 100 * sd([(ob - x) / (on - y) for x, y in zip(nb, nn)])}
    if redraw:
        r = random.Random(7)
        vals = []
        for _ in range(REDRAW):
            s = r.sample(wi, len(ac))
            vals.append(100 * eb / (mi(s) - mean(nulls(s, range(20)))))
        res["sd_redraw"] = sd(vals)
    return res

def measure(pages, redraw):
    r = coupling(pages)
    r["staff"] = retention(pages, {"sys", "line"}, redraw)
    r["bar"] = retention(pages, {"bar"}, redraw)
    return r

# Voynich, Timm, Bibles
def glyphs(w):
    return tuple(re.findall(r"cth|ckh|cph|cfh|ch|sh|[a-z]", w))

def zl(keep):
    lang, out = {}, []
    for raw in open(REPO + "/voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1" if keep else "", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        words = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            out.append((m[1], lang.get(m[1]), words))
    return out

def voynich(L, keep):
    pages, last = [], None
    for page, lang, words in zl(keep):
        if lang != L:
            continue
        new = page != last
        if new:
            pages.append([])
            last = page
        for k, w in enumerate(words):
            pages[-1].append(("line" if k == 0 and not new else "", glyphs(w)))
    return pages

def cut(words, unit):
    return [[("line" if k % 8 == 0 and k else "", unit(w)) for k, w in enumerate(words[i:i + 240])]
            for i in range(0, len(words), 240)]

def bible(name):
    raw = open(DL + "/bible/%s.xml" % name, encoding="utf-8").read()
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        cur = ""
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in "LM":
                cur += ch
            elif cur:
                words.append(cur)
                cur = ""
        if cur:
            words.append(cur)
        if len(words) >= 30000:
            break
    return words[:30000]

def timm():
    words = ["".join(re.findall(r"cth|ckh|cph|cfh|ch|sh|[a-z]", w))
             for line in open(REPO + "/voynich_phase6/data/timm_generated_text.txt")
             if not line.startswith("#") for w in line.split()]
    return cut(words, glyphs)

# chant
def chant_rows():
    def folio(f):
        m = re.match(r"(\d+)([rv]?)", f or "")
        return (int(m[1]), m[2]) if m else (10**9, "")
    def seq(s):
        try:
            return float(s)
        except ValueError:
            return 1e9
    with open(DL + "/cantus/csv/chant.csv", encoding="utf-8") as f:
        rows = [((r["source_id"], folio(r["folio"]), seq(r["sequence"])), r["volpiano"])
                for r in csv.DictReader(f) if r["volpiano"]]
    rows.sort(key=lambda r: r[0])
    return [v for _, v in rows]

def sample(vols, seed):
    pool = list(vols)
    random.Random(seed).shuffle(pool)
    out, n = [], 0
    for v in pool:
        k = len(re.findall(r"-{3,}", v))
        if k < 8:
            continue
        out.append(v)
        n += k
        if n >= 30000:
            break
    return out

RANK = {"": 0, "bar": 1, "sys": 2, "page": 3, "gap": 4}

def parse(v):
    """list of (break mark, word); word = syllables of neume strings"""
    v = re.sub(r"^1", "", v).replace("77", " P ").replace("7", " S ")
    v = re.sub(r"[345]", " B ", v).replace("6", " G ")
    v = re.sub(r"[iIwxyzWXYZ0128]", "", v)
    out, word, pending = [], [], ""
    syl, neume = [], ""
    for tok in re.findall(r" [PSBG] |[9a-sA-S]+|-+", v) + [" end "]:
        level = 3 if tok[0] == " " else min(len(tok), 3) if tok[0] == "-" else 0
        if level == 0:
            neume += tok
            continue
        if neume:
            syl.append(neume.lower())
            neume = ""
        if level >= 2 and syl:
            word.append(syl)
            syl = []
        if level == 3 and word:
            out.append((pending, word))
            word, pending = [], ""
        if tok[0] == " " and tok != " end ":
            b = {"P": "page", "S": "sys", "B": "bar", "G": "gap"}[tok[1]]
            if RANK[b] > RANK[pending]:
                pending = b
    return out

def chant_pages(parsed, level):
    pages = []
    for toks in parsed:
        page = []
        for brk, word in toks:
            if level == "word":
                units = ["".join(n for s in word for n in s)]
            elif level == "syllable":
                units = ["".join(s) for s in word]
            else:
                units = [n for s in word for n in s]
            page += [(brk if k == 0 else "", tuple(u)) for k, u in enumerate(u for u in units if u)]
        if page:
            pages.append(page)
    return pages

res = {"texts": {}}
for L in "AB":
    res["texts"]["Voynich " + L] = measure(voynich(L, False), True)
    res["texts"]["Voynich %s, braces kept" % L] = measure(voynich(L, True), True)
res["texts"]["Timm generator"] = measure(timm(), True)
for n in LANGS:
    res["texts"][n] = measure(cut(bible(n), tuple), True)
print("texts", flush=True)
vols = chant_rows()
seeds = []
for s in range(1, SEEDS + 1):
    ch = sample(vols, s)
    parsed = [parse(v) for v in ch]
    d = {"chants": len(ch)}
    for lv in ("word", "syllable", "neume"):
        d["Chant, " + lv] = measure(chant_pages(parsed, lv), False)
    seeds.append(d)
    print("seed", s, flush=True)
res["chant_seeds"] = seeds
json.dump(res, open(OUT + "/conv.json", "w"), indent=1, sort_keys=True)

# checks
def tol(sds, sh, digit):
    return 4 * math.sqrt(2 * sds**2 + sh**2 / 5 + sh**2 / OWN) + digit / 2

rows = []
def add(name, target, got, t, deciding, code="", where=""):
    ok = abs(got - target) <= t + 1e-9
    rows.append([name, "%g" % target, "%.6g" % got, "%.4g" % t, "yes" if deciding else "no",
                 "pass" if ok else "FAIL", "%.6g" % code if code != "" else "", where])

def num(s):
    return float(s.replace(",", "").replace("%", "").replace("+", ""))

report = open(LOG + "/results/t095_100.md", encoding="utf-8").read().split("\n")
add("chant sample, chants", num(re.search(r"(\d+) chants", report[0])[1]), seeds[0]["chants"], 0, True,
    where="results/t095_100.md:1")
for ln, line in enumerate(report, 1):
    c = [x.strip() for x in line.split("|")[1:-1]]
    if len(c) != 10 or not (c[0] in res["texts"] or c[0] in seeds[0]):
        continue
    name, where = c[0], "results/t095_100.md:%d" % ln
    chant = name.startswith("Chant")
    d = seeds[0][name] if chant else res["texts"][name]
    dec = chant or name.startswith("Voynich")
    over = lambda f: sd([f(x[name]) for x in seeds]) if chant else 0
    add(name + " units", num(c[1]), d["units"], 0, dec, where=where)
    add(name + " excess", num(c[2]), d["excess"], tol(over(lambda x: x["excess"]), d["sd_shuf"], .001),
        dec, d["excess_code"], where)
    add(name + " within MI", num(c[3]), d["within"],
        4 * math.sqrt(2) * over(lambda x: x["within"]) + .0005, False, where=where)
    add(name + " R", num(c[4]), d["R"], tol(over(lambda x: x["R"]), d["sd_shuf"] / d["within"], .01),
        dec, d["R_code"], where)
    for key, col in (("staff", 6), ("bar", 7)):
        m = re.match(r"(.+?)%? \(([\d,]+)\)", c[col])
        if not d[key]:
            continue
        sds = over(lambda x: x[key]["share"]) if chant else d[key]["sd_redraw"]
        add(name + " %s share %%" % key, num(m[1]), d[key]["share"], tol(sds, d[key]["sd_shuf"], 1),
            dec, d[key]["share_code"], where)
        add(name + " %s pairs" % key, num(m[2]), d[key]["pairs"], 0, dec, where=where)
for L, t in (("A", -6), ("B", 7)):
    d = res["texts"]["Voynich %s, braces kept" % L]["staff"]
    add("Voynich %s line share %%, braces kept" % L, t, d["share"], tol(d["sd_redraw"], d["sd_shuf"], 1),
        False, d["share_code"], "findings.csv:96")

# gates, on the 200-shuffle values and on the code's seeds
for tag, suf in (("recount", ""), ("code seeds", "_code")):
    for gate, f, bar in (("T095 excess above 0.452", lambda d: d["excess" + suf], .452),
                         ("T096 R at or above 0.28", lambda d: d["R" + suf], .28)):
        low = min(f(seeds[0]["Chant, " + l]) for l in ("word", "syllable", "neume"))
        rows.append(["gate %s (%s)" % (gate, tag), "refuted", "%.4f" % low, "", "yes",
                     "pass" if low >= bar else "FAIL", "", ""])
    s = seeds[0]["Chant, word"]["staff"]["share" + suf]
    rows.append(["gate T098 word staff share at or above 70 (%s)" % tag, "refuted", "%.2f" % s, "", "yes",
                 "pass" if s >= 70 else "FAIL", "", ""])
with open(OUT + "/checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "T095", "recount", "tolerance", "deciding", "pass", "code_seeds", "where"])
    w.writerows(rows)
print(len(rows), "rows;", sum(r[5] == "FAIL" for r in rows), "fail;",
      sum(r[4] == "yes" for r in rows), "deciding")
