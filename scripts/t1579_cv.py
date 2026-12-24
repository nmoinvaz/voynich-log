"""T1579 recount under the reviewed code's conventions (C1), written after the C0 counts were saved.
Own port of the loader, readers, T413d, T418a, T418b and T418f, controls included, with the reports' draw counts.
Usage: python3 -I -B scripts/t1579_cv.py DL OUT READING TEST
READING: logged | written | written-pf     TEST: head | t413d | t418a | t418b | t418f
Standard library only."""
import collections
import html
import random
import re
import statistics
import sys
import unicodedata

DL, OUT, READING, TEST = sys.argv[1:5]
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
UNIT = re.compile(r"\{[^}]*\}|@\d+;|cth|ckh|cph|cfh|ch|sh|[a-z]|\?")
CODE = re.compile(r"@(\d+);")
RARE = {132, 133, 156, 159, 176, 177, 180, 181, 183, 199, 216}
PF = {"p", "f", "cph", "cfh"}


def units(word):
    text = re.sub(r"\{([^}@]*)\}", r"\1", word).replace("'", "")
    found = UNIT.findall(text)
    assert "".join(found) == text, word
    return found


def read(word, reading):
    plain = re.sub(r"\{([^}]*)\}", r"\1", word)
    if re.fullmatch(r"[a-z]+", plain):
        return TOK.findall(plain)
    if reading == "logged":
        return None
    g = units(word)
    if reading == "written-pf":
        out = []
        for x in g:
            c = CODE.search(x)
            out.append(("cfh" if x.startswith("{") else "f") if c and int(c[1]) in RARE else x)
        return out
    return g


def lines(path, reading):
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"<[^>]*>", "", t).replace(",", ".")
        ws, gaps, g = [], [], False
        for x in t.split("."):
            x = x.strip()
            if x == "GAP":
                g = True
                continue
            gl = read(x, reading) if x else None
            if gl:
                ws.append(gl)
                gaps.append(g and bool(ws[:-1]))
                g = False
        if ws and lang.get(m[1]):
            out.append((lang[m[1]], m[1], ws, gaps, start, end))
    return out


def headers(path):
    out = {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h:
            out[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
    return out


def latin():
    raw = open("%s/bible/Latin.xml" % DL, encoding="utf-8").read()
    ws = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        ws += re.findall(r"[^\W\d_]+", html.unescape(seg).lower())
    out = []
    for x in ws:
        t = "".join(c for c in unicodedata.normalize("NFD", x) if unicodedata.category(c) != "Mn")
        t = "".join({"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}.get(c, c) for c in t.lower())
        t = "".join(c for c in t if c.isalpha()).replace("w", "uu").replace("j", "i").replace("k", "c")
        if t:
            out.append(t)
    return out


def pour(L, words):
    it = iter(words)
    return [(lg, pg, [tuple(next(it)) for _ in ws], gaps, st, en) for lg, pg, ws, gaps, st, en in L]


# ---------- T413d
def paras_of(L):
    paras, cur = [], []
    for l in L:
        if (l[4] or (cur and cur[-1][1] != l[1])) and cur:
            paras.append(cur)
            cur = []
        cur.append(l)
        if l[5]:
            paras.append(cur)
            cur = []
    if cur:
        paras.append(cur)
    return paras


def heads(L):
    out, body, first_para = collections.defaultdict(list), collections.defaultdict(list), {}
    for p in paras_of(L):
        pg = p[0][1]
        first_para.setdefault(pg, p)
        if len(p) >= 2:
            out[pg].append([tuple(w) for w in p[0][2]])
        body[pg] += [[tuple(w) for w in l[2]] for l in p[1:]]
    keep = {pg: hs for pg, hs in out.items() if len(hs) >= 2 and len(first_para[pg]) >= 2}
    return keep, body


def m1(ws):
    n = sum(len(w) for w in ws)
    return sum(g in PF for w in ws for g in w) / n if n else 0.0


def m2(ws):
    return sum(len(w) for w in ws) / len(ws) if ws else 0.0


NDRAW = 5000


def test(H, f, r):
    pages = sorted(H)
    vals = {pg: [f(h) for h in H[pg]] for pg in pages}

    def D(pick):
        return sum(v[k] - (sum(v) - v[k]) / (len(v) - 1) for v, k in zip((vals[p] for p in pages), pick)) / len(pages)
    obs = D([0] * len(pages))
    null = [D([r.randrange(len(vals[p])) for p in pages]) for _ in range(NDRAW)]
    return obs, sum(null) / NDRAW, (1 + sum(n >= obs for n in null)) / (NDRAW + 1), (1 + sum(n <= obs for n in null)) / (NDRAW + 1)


def plant413(L, lat9, r):
    out, seen = [], set()
    for lg, pg, ws, gaps, st, en in L:
        if pg not in seen:
            seen.add(pg)
            ws = [r.choice(lat9) if r.random() < .25 else w for w in ws]
        out.append((lg, pg, ws, gaps, st, en))
    return out


def run_t413d(ZL, IT, lat, w):
    r = random.Random(413)
    lat9 = sorted({tuple(x) for x in lat if len(x) >= 9})
    LZ = pour(ZL, lat)
    texts = [("Latin in the Voynich's lines", LZ, "neg"), ("Latin, long words planted in page heads", plant413(LZ, lat9, random.Random(4134)), "pos"),
             ("Voynich ZL", ZL, "ZL"), ("Voynich IT2a", IT, "IT2a")]
    for name, L, tag in texts:
        for lg in "AB":
            H, body = heads([l for l in L if l[0] == lg])
            row = "| %s | %s | %d |" % (name, lg, len(H))
            for f in (m1, m2):
                ph = sum(f(H[p][0]) for p in H) / len(H)
                lh = sum(f(h) for p in H for h in H[p][1:]) / sum(len(H[p]) - 1 for p in H)
                bd = sum(f(b) for p in H for b in body[p]) / max(sum(len(body[p]) for p in H), 1)
                obs, nm, pu, pl = test(H, f, r)
                row += " %.3f / %.3f / %.3f | %+.3f (%+.3f) | %.4f / %.4f |" % (ph, lh, bd, obs, nm, pu, pl)
            w(row)


# ---------- T418a / f
def side(pg):
    m = re.match(r"f(\d+)([rv])(\d?)", pg)
    return int(m[1]), m[2], int(m[3] or 0)


def paragraphs(L):
    paras, cur = [], []
    for i, l in enumerate(L):
        if (l[4] or (cur and L[cur[-1]][1] != l[1])) and cur:
            paras.append(cur)
            cur = []
        cur.append(i)
        if l[5]:
            paras.append(cur)
            cur = []
    if cur:
        paras.append(cur)
    return paras


def page_heads(L):
    out, seen = {}, set()
    for p in paragraphs(L):
        pg = L[p[0]][1]
        if pg in seen:
            continue
        seen.add(pg)
        if len(p) >= 2:
            out[pg] = p[0]
    return out


def leaves(pages):
    by = collections.defaultdict(dict)
    for pg in sorted(pages, key=lambda p: side(p)[2]):
        f, s, _ = side(pg)
        by[f].setdefault(s, pg)
    return {f: (v["r"], v["v"]) for f, v in by.items() if "r" in v and "v" in v}


def diffsA(L, PH, LV):
    return [m1(L[PH[a]][2]) - m1(L[PH[b]][2]) for a, b in LV.values()]


def signflip(d, r, ND=10000):
    obs = sum(d) / len(d)
    ge = 0
    for _ in range(ND):
        ge += sum(x if r.random() < .5 else -x for x in d) / len(d) >= obs
    return obs, (1 + ge) / (ND + 1)


def ci(d, r, NB=5000):
    b = sorted(sum(r.choice(d) for _ in d) / len(d) for _ in range(NB))
    return b[int(.025 * NB)], b[int(.975 * NB) - 1]


def plantA(L, PH, latpf, q, r):
    rh = {i for pg, i in PH.items() if side(pg)[1] == "r"}
    return [(lg, pg, [r.choice(latpf) if r.random() < q else w for w in ws] if i in rh else ws, gaps, st, en)
            for i, (lg, pg, ws, gaps, st, en) in enumerate(L)]


def run_t418a(ZL, IT, lat, w, HD):
    r = random.Random(418)
    latpf = sorted({tuple(x) for x in lat if "p" in x or "f" in x})
    ZA = [l for l in ZL if l[0] == "A"]
    PHA = page_heads(ZA)
    LVA = leaves(PHA)
    off = len(lat) // 20
    pours = [[l for l in pour(ZL, lat[k * off:] + lat[:k * off]) if l[0] == "A"] for k in range(20)]
    neg = [signflip(diffsA(P, PHA, LVA), r)[1] for P in pours]
    fa = sum(p <= .05 for p in neg)
    base = [statistics.mean(diffsA(P, PHA, LVA)) for P in pours]
    q, pos, add = None, [], 0
    for qq in [.02 * k for k in range(1, 26)]:
        pl = [plantA(P, PHA, latpf, qq, random.Random(4180 + k)) for k, P in enumerate(pours)]
        dd = [diffsA(P, PHA, LVA) for P in pl]
        add = statistics.mean(statistics.mean(d) - b for d, b in zip(dd, base))
        if add >= .011:
            q = qq
            pos = [signflip(d, r)[1] for d in dd]
            break
    det = sum(p <= .05 for p in pos)
    w("control negative: leaves %d false alarms %d/20 mean dbar %+.4f" % (len(LVA), fa, statistics.mean(base)))
    w("control positive: q %s mean added %+.4f detected %d/20" % (q, add, det))
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "AB":
            LL = [l for l in L if l[0] == lg]
            PH = page_heads(LL)
            LV = leaves(PH)
            d = diffsA(LL, PH, LV)
            rm = statistics.mean(m1(LL[PH[a]][2]) for a, _ in LV.values())
            vm = statistics.mean(m1(LL[PH[b]][2]) for _, b in LV.values())
            obs, p = signflip(d, r)
            lo, hi = ci(d, r)
            w("| %s | %s | %d | %.3f | %.3f | %+.4f | %+.4f to %+.4f | %.4f |" % (name, lg, len(LV), rm, vm, obs, lo, hi, p))
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "AB":
            LL = [l for l in L if l[0] == lg]
            PH = page_heads(LL)
            g = collections.defaultdict(list)
            for pg, i in PH.items():
                fl = HD.get(pg, HD.get(re.sub(r"\d$", "", pg), {})).get("F", "?")
                g[("outer", side(pg)[1]) if fl in "abcdef" else ("inner", side(pg)[1])].append(m1(LL[i][2]))
            for h in ("outer", "inner"):
                c = ["%.3f (%d)" % (statistics.mean(g[(h, s)]), len(g[(h, s)])) if g[(h, s)] else "-" for s in "rv"]
                w("| half | %s | %s | %s | %s | %s |" % (name, lg, h, c[0], c[1]))


def later_heads(L):
    out, seen = collections.defaultdict(list), set()
    for p in paragraphs(L):
        pg = L[p[0]][1]
        if pg not in seen:
            seen.add(pg)
            continue
        if len(p) >= 2:
            out[pg].append(p[0])
    return dict(out)


def diffsF(L, LH, LV):
    return [statistics.mean(m1(L[i][2]) for i in LH[a]) - statistics.mean(m1(L[i][2]) for i in LH[b]) for a, b in LV.values()]


def plantF(L, LH, latpf, q, r):
    rh = {i for pg, ix in LH.items() if side(pg)[1] == "r" for i in ix}
    return [(lg, pg, [r.choice(latpf) if r.random() < q else w for w in ws] if i in rh else ws, gaps, st, en)
            for i, (lg, pg, ws, gaps, st, en) in enumerate(L)]


def run_t418f(ZL, IT, lat, w):
    r = random.Random(4186)
    latpf = sorted({tuple(x) for x in lat if "p" in x or "f" in x})
    ZB = [l for l in ZL if l[0] == "B"]
    LHB = later_heads(ZB)
    LVB = leaves(LHB)
    off = len(lat) // 20
    pours = [[l for l in pour(ZL, lat[k * off:] + lat[:k * off]) if l[0] == "B"] for k in range(20)]
    neg = [signflip(diffsF(P, LHB, LVB), r)[1] for P in pours]
    fa = sum(p <= .05 for p in neg)
    base = [statistics.mean(diffsF(P, LHB, LVB)) for P in pours]
    q, pos, add = None, [], 0
    for qq in [.02 * k for k in range(1, 26)]:
        dd = [diffsF(plantF(P, LHB, latpf, qq, random.Random(4186 + k)), LHB, LVB) for k, P in enumerate(pours)]
        add = statistics.mean(statistics.mean(d) - b for d, b in zip(dd, base))
        if add >= .011:
            q = qq
            pos = [signflip(d, r)[1] for d in dd]
            break
    det = sum(p <= .05 for p in pos)
    w("control negative: leaves %d false alarms %d/20 mean dbar %+.4f" % (len(LVB), fa, statistics.mean(base)))
    w("control positive: q %s mean added %+.4f detected %d/20" % (q, add, det))
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "BA":
            LL = [l for l in L if l[0] == lg]
            LH = later_heads(LL)
            LV = leaves(LH)
            d = diffsF(LL, LH, LV)
            rm = statistics.mean(statistics.mean(m1(LL[i][2]) for i in LH[a]) for a, _ in LV.values())
            vm = statistics.mean(statistics.mean(m1(LL[i][2]) for i in LH[b]) for _, b in LV.values())
            obs, p = signflip(d, r)
            lo, hi = ci(d, r)
            w("| %s | %s | %d | %.3f | %.3f | %+.4f | %+.4f to %+.4f | %.4f |" % (name, lg, len(LV), rm, vm, obs, lo, hi, p))


# ---------- T418b
SECS = {"A": ("H", "P"), "B": ("H", "B", "S")}


def dvals(H):
    return {pg: m1(h[0]) - sum(m1(x) for x in h[1:]) / (len(h) - 1) for pg, h in H.items()}


def qtest(dv, sec, lg, r, NQ=10000):
    pages = [p for p in dv if sec[p] in SECS[lg]]
    d = [dv[p] for p in pages]
    lab = [sec[p] for p in pages]
    da = sum(d) / len(d)

    def Q(lb):
        g = collections.defaultdict(list)
        for x, s in zip(d, lb):
            g[s].append(x)
        return sum(len(v) * (sum(v) / len(v) - da) ** 2 for v in g.values())
    obs = Q(lab)
    ge = 0
    for _ in range(NQ):
        r.shuffle(lab)
        ge += Q(lab) >= obs
    return obs, (1 + ge) / (NQ + 1)


def plantB(L, latpf, q, keep, r):
    PH = {i for pg, i in page_heads(L).items() if keep(pg)}
    return [(lg, pg, [r.choice(latpf) if r.random() < q else w for w in ws] if i in PH else ws, gaps, st, en)
            for i, (lg, pg, ws, gaps, st, en) in enumerate(L)]


def recipe_p(L, sec, r):
    H, _ = heads([l for l in L if l[0] == "B"])
    HS = {p: h for p, h in H.items() if sec[p] == "S"}
    return test(HS, m1, r)[2]


def qp(L, sec, lg, r):
    H, _ = heads([l for l in L if l[0] == lg])
    return qtest(dvals(H), sec, lg, r)[1]


def run_t418b(ZL, IT, lat, w, sec):
    r = random.Random(4182)
    latpf = sorted({tuple(x) for x in lat if "p" in x or "f" in x})
    off = len(lat) // 20
    pours = [pour(ZL, lat[k * off:] + lat[:k * off]) for k in range(20)]

    def meanD(P):
        H, _ = heads([l for l in P if l[0] == "B"])
        return statistics.mean(dvals(H).values())
    base = [meanD(P) for P in pours]
    q, add = None, 0
    for qq in [.02 * k for k in range(1, 26)]:
        add = statistics.mean(meanD(plantB(P, latpf, qq, lambda pg: True, random.Random(4182 + k))) - b for k, (P, b) in enumerate(zip(pours, base)))
        if add >= .017:
            q = qq
            break
    uni = [plantB(P, latpf, q, lambda pg: True, random.Random(4182 + k)) for k, P in enumerate(pours)]
    herb = [plantB(P, latpf, q, lambda pg: sec[pg] == "H", random.Random(4182 + k)) for k, P in enumerate(pours)]
    c = {"neg_qA": sum(qp(P, sec, "A", r) <= .05 for P in pours), "neg_qB": sum(qp(P, sec, "B", r) <= .05 for P in pours),
         "neg_rec": sum(recipe_p(P, sec, r) <= .05 for P in pours), "uni_rec": sum(recipe_p(P, sec, r) <= .05 for P in uni),
         "uni_qA": sum(qp(P, sec, "A", r) <= .05 for P in uni), "uni_qB": sum(qp(P, sec, "B", r) <= .05 for P in uni),
         "herb_qB": sum(qp(P, sec, "B", r) <= .05 for P in herb)}
    w("controls: q %s mean added D %+.4f %s" % (q, add, c))
    res = {}
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "AB":
            H, _ = heads([l for l in L if l[0] == lg])
            dv = dvals(H)
            for s in sorted({sec[p] for p in H}, key=lambda s: (s not in SECS[lg], s)):
                Hs = {p: h for p, h in H.items() if sec[p] == s}
                d = [dv[p] for p in Hs]
                ph = statistics.mean(m1(h[0]) for h in Hs.values())
                lh = statistics.mean(m1(x) for h in Hs.values() for x in h[1:])
                b = sorted(statistics.mean(r.choice(d) for _ in d) for _ in range(2000))
                p = test(Hs, m1, r)[2]
                w("| %s | %s | %s%s | %d | %.3f / %.3f | %+.4f | %+.4f to %+.4f | %.4f |" % (
                    name, lg, s, "" if s in SECS[lg] else " (not tested)", len(Hs), ph, lh, statistics.mean(d), b[50], b[1949], p))
            res[(name, lg)] = qtest(dv, sec, lg, r)
            w("| %s | %s | Q %.5f | p %.4f |" % (name, lg, res[(name, lg)][0], res[(name, lg)][1]))


def main():
    out = []

    def w(s):
        out.append(s)
        print(s, flush=True)
    ZL = lines("%s/ivtff/ZL3b-n.txt" % DL, READING)
    IT = lines("%s/ivtff/IT2a-n.txt" % DL, READING)
    w("## %s %s: ZL lines %d, IT2a lines %d" % (TEST, READING, len(ZL), len(IT)))
    if TEST == "head":
        for name, L in (("ZL", ZL), ("IT2a", IT)):
            st = [l for l in L if l[4]]
            w("%s: lines %d, words %d, head lines %d, words in head lines %d" % (name, len(L), sum(len(l[2]) for l in L), len(st), sum(len(l[2]) for l in st)))
    else:
        lat = latin()
        if TEST == "t413d":
            run_t413d(ZL, IT, lat, w)
        elif TEST == "t418a":
            run_t418a(ZL, IT, lat, w, headers("%s/ivtff/ZL3b-n.txt" % DL))
        elif TEST == "t418f":
            run_t418f(ZL, IT, lat, w)
        elif TEST == "t418b":
            run_t418b(ZL, IT, lat, w, {p: h.get("I", "?") for p, h in headers("%s/ivtff/ZL3b-n.txt" % DL).items()})
    open("%s/cv_%s_%s.md" % (OUT, TEST, READING), "w").write("\n".join(out) + "\n")


main()
