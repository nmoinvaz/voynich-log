"""T1357: independent recount of T163 (length-binned first-line JS). Standard library only."""
import math, random, re, sys, os
from collections import Counter

DL, OUT = sys.argv[1], sys.argv[2]
NDRAW = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
SEED = 1357
OPT = dict(split_comma=True, unit="glyph", weight="both", base=2, drop_q=True,
           alt=0, cap=0, later_skip=0, renorm=True, strict=False, para="pct", ltok="ws")
if len(sys.argv) > 4:
    for kv in sys.argv[4].split(","):
        k, v = kv.split("=")
        OPT[k] = {"True": True, "False": False}.get(v, int(v) if v.lstrip("-").isdigit() else v)

LOC = re.compile(r"^<(f\d+[rv]\d*)\.(\d+),([^>;]*)[^>]*>\s*(.*)$")
PAGE = re.compile(r"^<(f\d+[rv]\d*)>\s+<!\s*(.*)>")
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")


def clean(txt):
    para_start = "<%>" in txt
    para_end = "<$>" in txt
    seps_tags = ("<->",) if OPT["strict"] else ("<->", "<~>")
    txt = re.sub(r"<[^>]*>", lambda m: "." if m.group(0) in seps_tags else "", txt)
    for _ in range(3):
        txt = re.sub(r"\[([^\[\]:]*):[^\[\]]*\]", lambda m: m.group(1) if OPT["alt"] == 0 else "", txt)
    txt = txt.replace("{", "").replace("}", "").replace("'", "")
    seps = r"[.,]" if OPT["split_comma"] else r"\."
    words = [w for w in re.split(seps, txt) if w]
    if OPT["strict"]:
        words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
    elif OPT["drop_q"]:
        words = [w for w in words if "?" not in w]
    return para_start, para_end, words


def wlen(w):
    n = len(UNIT.findall(w)) if OPT["unit"] == "glyph" else len(w)
    return min(n, OPT["cap"]) if OPT["cap"] else n


def read_zl():
    paras = {"A": [], "B": []}
    lang = None
    cur = None
    anomalies = Counter()
    outl = []
    lastpg = None
    for line in open(os.path.join(DL, "ivtff", "ZL3b-n.txt"), encoding="utf-8"):
        line = line.rstrip("\n")
        m = PAGE.match(line)
        if m:
            mm = re.search(r"\$L=(\w)", m.group(2))
            lang = mm.group(1) if mm else None
            if cur is not None:
                anomalies["open_at_page_end"] += 1
                cur = None
            continue
        m = LOC.match(line)
        if not m:
            continue
        pg = m.group(1)
        typ = m.group(3).split(",")[-1]
        if len(typ) < 2 or typ[1] != "P":
            continue
        s, e, words = clean(m.group(4))
        if OPT["para"] == "start":
            s = s or typ[0] == "@" or pg != lastpg
            lastpg = pg
            if s:
                cur = []
                paras.setdefault("_all", []).append(cur)
                paras.setdefault(lang, [])
                cur_lang = lang
                outl.append((lang, cur))
            if cur is None:
                cur = []
                outl.append((lang, cur))
            if words:
                cur.append(words)
            continue
        if s:
            if cur is not None:
                anomalies["restart_before_end"] += 1
            cur = []
        if cur is None:
            anomalies["line_outside_para"] += 1
            cur = []
        cur.append(words)
        if e:
            if lang in paras:
                paras[lang].append(cur)
            cur = None
    if OPT["para"] == "start":
        paras = {"A": [], "B": []}
        for lg, c in outl:
            if lg in paras and c:
                paras[lg].append(c)
    return paras, anomalies


def js_binned(first, later):
    """first, later: Counter of words."""
    bl_f, bl_l = {}, {}
    for w, c in first.items():
        if c:
            bl_f.setdefault(wlen(w), {})[w] = c
    for w, c in later.items():
        if c:
            bl_l.setdefault(wlen(w), {})[w] = c
    tot = 0.0
    wsum = 0.0
    log = math.log2 if OPT["base"] == 2 else math.log
    for L in sorted(set(bl_f) & set(bl_l)):
        f, l = bl_f[L], bl_l[L]
        nf, nl = sum(f.values()), sum(l.values())
        js = 0.0
        for w in f:
            p = f[w] / nf
            q = l.get(w, 0) / nl
            js += 0.5 * p * log(p / ((p + q) / 2))
        for w in l:
            q = l[w] / nl
            p = f.get(w, 0) / nf
            js += 0.5 * q * log(q / ((p + q) / 2))
        wt = {"both": nf + nl, "first": nf, "later": nl}[OPT["weight"]]
        tot += wt * js
        wsum += wt
    if not OPT["renorm"]:
        wsum = sum(sum(d.values()) for d in bl_f.values()) + sum(sum(d.values()) for d in bl_l.values())
    return tot / wsum if wsum else float("nan")


def analyse(name, paras, ndraw, rng, unit=None):
    if unit:
        OPT["unit"] = unit
    paras = [p for p in paras if len(p) >= 2]
    lc = [[Counter(w) for w in p] for p in paras]
    total = Counter()
    for p in lc:
        for c in p:
            total.update(c)
    ntok = sum(total.values())

    def stat(sel):
        first = Counter()
        sub = Counter()
        for p, k in zip(paras, sel):
            first.update(p[k][1:])
            sub.update(lc_cache[id(p)][k])
            # later = total minus selected lines (full), done below
        return first, sub

    lc_cache = {id(p): c for p, c in zip(paras, lc)}

    def value(sel):
        first = Counter()
        removed = Counter()
        for p, c, k in zip(paras, lc, sel):
            first.update(p[k][1:])
            removed.update(c[k])
        later = Counter(total)
        later.subtract(removed)
        if OPT["later_skip"]:
            for p_, c_, k_ in zip(paras, lc, sel):
                for i_, ln_ in enumerate(p_):
                    if i_ != k_ and ln_:
                        later[ln_[0]] -= 1
        return js_binned(first, later)

    obs = value([0] * len(paras))
    nulls = []
    for _ in range(ndraw):
        nulls.append(value([rng.randrange(len(p)) for p in paras]))
    mean = sum(nulls) / ndraw
    sd = math.sqrt(sum((x - mean) ** 2 for x in nulls) / (ndraw - 1))
    ge = sum(1 for x in nulls if x >= obs)
    p = (1 + ge) / (ndraw + 1)
    nfirst = sum(len(p_[0]) - 1 for p_ in paras)
    lens = Counter(wlen(w) for c in total.elements() for w in [c])
    return dict(name=name, paras=len(paras), lines=sum(len(p) for p in paras), tokens=ntok,
                first_tokens=nfirst, obs=obs, null_mean=mean, null_sd=sd, se=sd / math.sqrt(ndraw),
                ge=ge, p=p, draws=ndraw)


def latin():
    t = open(os.path.join(DL, "bible", "Latin.xml"), encoding="utf-8").read()
    segs = re.findall(r"<seg id=[^>]*>(.*?)</seg>", t, re.S)
    if OPT["ltok"] == "ws":
        words = " ".join(segs).lower().split()[:60000]
        lines = [words[i:i + 8] for i in range(0, len(words) - 7, 8)]
        return [lines[i:i + 5] for i in range(0, len(lines) - 4, 5)]
    import html, unicodedata
    words = []
    for seg in segs:
        cur = []
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in "LM":
                cur.append(ch)
            elif cur:
                words.append("".join(cur)); cur = []
        if cur:
            words.append("".join(cur))
    words = words[:60000]
    out = []
    for i in range(0, len(words) - 40, 40):
        out.append([words[i + j * 8:i + (j + 1) * 8] for j in range(5)])
    return out


def main():
    rng = random.Random(SEED)
    res = []
    lat = analyse("Latin", latin(), NDRAW, rng, unit="char")
    res.append(lat)
    if lat["p"] >= 0.05:
        zl, anom = read_zl()
        for k in "AB":
            res.append(analyse("Voynich " + k, zl[k], NDRAW, rng, unit="glyph"))
    else:
        anom = Counter()
        print("CONTROL FAILED: Latin p < .05; Voynich not scored")
    lines = ["opts=%s draws=%d seed=%d" % (sorted(OPT.items()), NDRAW, SEED),
             "anomalies=%s" % dict(anom)]
    for r in res:
        lines.append("%s paras=%d lines=%d tokens=%d first_tokens=%d obs=%.4f null_mean=%.4f null_sd=%.4f se=%.5f ge=%d p=%.4f"
                     % (r["name"], r["paras"], r["lines"], r["tokens"], r["first_tokens"], r["obs"],
                        r["null_mean"], r["null_sd"], r["se"], r["ge"], r["p"]))
    open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


main()
