"""T1464: independent recount of T418c and T418c2. Standard library only; no import of the reviewed scripts.
usage: t1464_recount.py DATA_DIR OUT_DIR PART BRACE [TEXT]
  DATA_DIR holds ivtff/ZL3b-n.txt, ivtff/IT2a-n.txt, bible/Latin.xml
  PART: c (T418c: Voynich rows, Latin controls) | c2 (T418c2 rows and shuffled-word controls) | cplant (plant spread)
  BRACE: keep | delete  (letters inside {...} kept or deleted)
  TEXT (c2 only): ZL or IT2a
Writes OUT_DIR/<part>_<brace>[_<text>].csv with rows study,key,value."""
import collections, csv, html, math, random, re, statistics, sys, unicodedata
from pathlib import Path

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
HDR = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")
NBOOT, STRATA = 2000, (3, 4, 5, 6, 7, 8)


def read_lines(path, brace):
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = HDR.match(raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = LOC.match(raw)
        if not m or not lang.get(m[1]):
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1", t) if brace == "keep" else re.sub(r"\{[^}]*\}", "", t)
        words, gap = [], False
        for x in re.split(r"[.,]", t):
            if not x:
                continue
            if x == "GAP":
                gap = gap or bool(words)
                continue
            words.append(TOK.findall(x) if re.fullmatch(r"[a-z]+", x) else None)
        if words:
            chars = sum(len(re.sub(r"[^a-z?]", "", x)) for x in re.split(r"[.,]", t) if x != "GAP") + len(words) - 1
            out.append(dict(lg=lang[m[1]], page=m[1], ws=words, chars=chars, start=start, end=end, gap=gap,
                            ref="%s.%s" % (m[1], m[2])))
    for i, l in enumerate(out):
        l["pfirst"] = l["start"] or i == 0 or out[i - 1]["page"] != l["page"] or out[i - 1]["end"]
        l["plast"] = l["end"] or i == len(out) - 1 or out[i + 1]["page"] != l["page"] or out[i + 1]["start"]
    return out


def page_medians(L, lg):
    by = collections.defaultdict(list)
    for l in L:
        if l["lg"] == lg and not l["plast"]:
            by[l["page"]].append(l["chars"])
    return {p: statistics.median(v) for p, v in by.items()}


def s_of(ws):
    mid = [w for w in ws[1:-1] if w is not None]
    return sum(len(w) for w in mid) / len(mid) - len(ws[-1])


def classify(L, lg):
    med = page_medians(L, lg)
    full, short, ff = [], [], []
    for l in L:
        if l["lg"] != lg or l["gap"] or l["page"] not in med or (l["pfirst"] and l["plast"]):
            continue
        ws = l["ws"]
        if ws[-1] is None:
            continue
        rd = [w for w in ws if w is not None]
        if len(rd) < 3 or not any(w is not None for w in ws[1:-1]):
            continue
        rec = (l["page"], min(len(rd), 8), s_of(ws), tuple(ws[-1]))
        fill = l["chars"] / med[l["page"]]
        if not l["plast"] and not l["pfirst"]:
            full.append(rec)
        elif l["plast"] and fill <= .6:
            short.append(rec)
        elif l["plast"] and fill >= .9:
            ff.append(rec)
    return full, short, ff


def stat(full, short):
    fs, ss = collections.defaultdict(list), collections.defaultdict(list)
    for p, n, s, _ in full:
        fs[n].append(s)
    for p, n, s, _ in short:
        ss[n].append(s)
    ok = [n for n in ss if len(fs[n]) >= 10]
    tot = sum(len(ss[n]) for n in ok)
    if not tot:
        return float("nan"), float("nan"), 0
    F = sum(len(ss[n]) / tot * sum(fs[n]) / len(fs[n]) for n in ok)
    Sh = sum(s for n in ok for s in ss[n]) / tot
    return F, Sh, tot


def boot_c(full, short, rng):
    """page-resampled F and R samples. Per page: strata sums for full and short lines."""
    pages = sorted({x[0] for x in full + short})
    fsum = {p: [[0.0, 0] for _ in STRATA] for p in pages}
    ssum = {p: [[0.0, 0] for _ in STRATA] for p in pages}
    for p, n, s, _ in full:
        a = fsum[p][n - 3]; a[0] += s; a[1] += 1
    for p, n, s, _ in short:
        a = ssum[p][n - 3]; a[0] += s; a[1] += 1
    Fs, Rs = [], []
    k = len(pages)
    for _ in range(NBOOT):
        fa = [[0.0, 0] for _ in STRATA]; sa = [[0.0, 0] for _ in STRATA]
        for _i in range(k):
            p = pages[int(rng.random() * k)]
            for j in range(6):
                a = fsum[p][j]; fa[j][0] += a[0]; fa[j][1] += a[1]
                b = ssum[p][j]; sa[j][0] += b[0]; sa[j][1] += b[1]
        ok = [j for j in range(6) if sa[j][1] and fa[j][1] >= 10]
        tot = sum(sa[j][1] for j in ok)
        if not tot:
            continue
        F = sum(sa[j][1] / tot * fa[j][0] / fa[j][1] for j in ok)
        Sh = sum(sa[j][0] for j in ok) / tot
        Fs.append(F); Rs.append(Sh / F if F else float("inf"))
    return Fs, Rs


def ends(v):
    v = sorted(v); k = len(v)
    return v[int(.025 * k)], v[int(.975 * k) - 1], statistics.pstdev(v)


def verdict(Fci, Rci):
    if Fci[0] <= 0:
        return "not scored (no shortening in full lines)"
    return "margin fitting" if Rci[1] < .5 else "line-end form" if Rci[0] > .5 else "undecided"


def row_c(full, short, ff, rng):
    F, Sh, n = stat(full, short)
    Fs, Rs = boot_c(full, short, rng)
    Flo, Fhi, Fsd = ends(Fs); Rlo, Rhi, Rsd = ends(Rs)
    F2, S2, _ = stat(full, ff)
    return dict(nfull=len(full), nshort=n, nff=len(ff), F=F, Sh=Sh, R=Sh / F if F else float("nan"), Flo=Flo, Fhi=Fhi,
                Fsd=Fsd, Rlo=Rlo, Rhi=Rhi, Rsd=Rsd, S2=S2, F2=F2, verdict=verdict((Flo, Fhi), (Rlo, Rhi)),
                B=len(Fs))


def latin_words(path):
    raw = Path(path).read_text(encoding="utf-8"); out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        for w in re.findall(r"[^\W\d_]+", html.unescape(seg).lower()):
            t = "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")
            t = "".join({"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}.get(c, c) for c in t)
            t = "".join(c for c in t if c.isalpha()).replace("w", "uu").replace("j", "i").replace("k", "c")
            if t:
                out.append(t)
    return out


def pour(L, lat, plant, rng, bylen):
    it = iter(lat); out = []
    for l in L:
        ws = [list(next(it)) if w is not None else None for w in l["ws"]]
        last = ws[-1]
        if plant and last and (plant == "form" or not l["plast"]) and len(last) >= 4 and rng.random() < .2:
            ws[-1] = list(rng.choice(bylen[len(last) - 2]))
        out.append(dict(l, ws=ws))
    return out


def fmt_c(name, lg, r):
    return "| %s | %s | %d / %d / %d | %+.3f (%+.3f to %+.3f) | %+.3f | %.2f (%.2f to %.2f) | %+.3f vs %+.3f | %s |" % (
        name, lg, r["nfull"], r["nshort"], r["nff"], r["F"], r["Flo"], r["Fhi"], r["Sh"], r["R"], r["Rlo"], r["Rhi"],
        r["S2"], r["F2"], r["verdict"])


def part_c(data, brace, w):
    ZL = read_lines(data / "ivtff/ZL3b-n.txt", brace); IT = read_lines(data / "ivtff/IT2a-n.txt", brace)
    rng = random.Random(14640)
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "AB":
            full, short, ff = classify(L, lg)
            nm = lambda X: [x for x in X if x[3][-1] not in ("m", "g")]
            for var, a in (("all", (full, short, ff)), ("noMG", (nm(full), nm(short), nm(ff)))):
                r = row_c(*a, rng)
                for k, v in r.items():
                    w.writerow(["c", "voy|%s|%s|%s|%s" % (name, lg, var, k), v])
                print(fmt_c("Voynich %s %s" % (name, var), lg, r), file=sys.stderr, flush=True)
    lat = latin_words(data / "bible/Latin.xml"); off = len(lat) // 10
    bylen = collections.defaultdict(list)
    for x in sorted(set(lat)):
        bylen[len(x)].append(x)
    tally = collections.Counter()
    for plant in (None, "margin", "form"):
        for k in range(10):
            P = pour(ZL, lat[k * off:] + lat[:k * off], plant, random.Random(14641 + k), bylen)
            r = row_c(*classify(P, "B"), rng)
            tally[(plant or "no", r["verdict"])] += 1
            for kk, v in r.items():
                w.writerow(["c", "lat|%s|%d|%s" % (plant or "no", k + 1, kk), v])
            print(fmt_c("Latin %s pour %d" % (plant or "no", k + 1), "B", r), file=sys.stderr, flush=True)
    for (p, v), c in sorted(tally.items()):
        w.writerow(["c", "tally|%s|%s" % (p, v), c])
    ctl = tally[("margin", "margin fitting")] >= 8 and tally[("form", "line-end form")] >= 8 and \
        10 - tally[("no", "not scored (no shortening in full lines)")] <= 1
    w.writerow(["c", "controls", "pass" if ctl else "FAIL"])


def part_cplant(data, brace, w):
    """spread of F and Sh over plant draws, pours 1-3, point values only (no resampling)."""
    ZL = read_lines(data / "ivtff/ZL3b-n.txt", brace)
    lat = latin_words(data / "bible/Latin.xml"); off = len(lat) // 10
    bylen = collections.defaultdict(list)
    for x in sorted(set(lat)):
        bylen[len(x)].append(x)
    for plant in ("margin", "form"):
        for k in range(3):
            Fv, Sv = [], []
            for d in range(40):
                P = pour(ZL, lat[k * off:] + lat[:k * off], plant, random.Random(900000 + 1000 * k + d), bylen)
                F, Sh, _ = stat(*classify(P, "B")[:2])
                Fv.append(F); Sv.append(Sh)
            w.writerow(["cplant", "%s|%d|F_mean" % (plant, k + 1), statistics.mean(Fv)])
            w.writerow(["cplant", "%s|%d|F_sd" % (plant, k + 1), statistics.stdev(Fv)])
            w.writerow(["cplant", "%s|%d|Sh_mean" % (plant, k + 1), statistics.mean(Sv)])
            w.writerow(["cplant", "%s|%d|Sh_sd" % (plant, k + 1), statistics.stdev(Sv)])


def eligible(L, lg):
    med = page_medians(L, lg); out = []
    for l in L:
        if l["lg"] != lg or l["gap"] or l["page"] not in med:
            continue
        if not l["plast"]:
            g = None if l["pfirst"] else "N"
        elif l["pfirst"]:
            g = None
        else:
            fill = l["chars"] / med[l["page"]]
            g = "SF" if fill <= .6 else "FF" if fill >= .85 else None
        ws = l["ws"]
        if g and ws[-1] is not None and sum(x is not None for x in ws) >= 3 and any(x is not None for x in ws[1:-1]):
            out.append((g, l["page"], ws))
    return out


def groups(E, rng):
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for g, p, ws in E:
        by[g][p].append(s_of(ws))
    out = {}
    for g in ("N", "FF", "SF"):
        pages = sorted(by[g]); n = sum(len(by[g][p]) for p in pages)
        if not n:
            out[g] = (0, float("nan"), float("nan"), float("nan"), float("nan")); continue
        sm = [sum(by[g][p]) for p in pages]; ct = [len(by[g][p]) for p in pages]; k = len(pages)
        b = []
        for _ in range(NBOOT):
            a = c = 0
            for _i in range(k):
                j = int(rng.random() * k); a += sm[j]; c += ct[j]
            b.append(a / c)
        lo, hi, sd = ends(b)
        out[g] = (n, sum(sm) / n, lo, hi, sd)
    return out


def shuffle(E, rng):
    pool = collections.defaultdict(list)
    for g, p, ws in E:
        pool[p] += [w for w in ws if w is not None]
    for p in sorted(pool):
        rng.shuffle(pool[p])
    it = {p: iter(v) for p, v in pool.items()}
    return [(g, p, [next(it[p]) if x is not None else None for x in ws]) for g, p, ws in E], pool


PLANTS = {"margin": {"N", "FF"}, "form": {"N", "FF", "SF"}, "continuation": {"N"}}


def plant_c2(E, pool, kind, rng):
    bylen = {p: collections.defaultdict(list) for p in pool}
    for p, v in pool.items():
        for x in v:
            bylen[p][len(x)].append(x)
    out = []
    for g, p, ws in E:
        last = ws[-1]
        if g in PLANTS[kind] and rng.random() < .3 and bylen[p].get(len(last) - 2):
            ws = ws[:-1] + [rng.choice(bylen[p][len(last) - 2])]
        out.append((g, p, ws))
    return out


def part_c2(data, brace, w, name):
    fn = {"ZL": "ZL3b-n", "IT2a": "IT2a-n"}[name]
    L = read_lines(data / ("ivtff/%s.txt" % fn), brace)
    rng = random.Random(14642)
    for lg in "AB":
        E = eligible(L, lg)
        for kind in ("none", "margin", "form", "continuation"):
            rec = 0
            cells = collections.defaultdict(list)
            for k in range(10):
                rr = random.Random(146420 + 10 * k)
                X, pool = shuffle(E, rr)
                if kind != "none":
                    X = plant_c2(X, pool, kind, rr)
                G = groups(X, rng); want = PLANTS.get(kind, set())
                ok = all((G[g][2] > 0) if g in want else (G[g][2] <= 0 <= G[g][3]) for g in ("N", "FF", "SF"))
                rec += ok
                for g in ("N", "FF", "SF"):
                    cells[g].append(G[g])
                    if k == 0:
                        for i, f in enumerate(("n", "mean", "lo", "hi", "sd")):
                            w.writerow(["c2", "ctl|%s|%s|%s|run1|%s|%s" % (name, lg, kind, g, f), G[g][i]])
            w.writerow(["c2", "ctl|%s|%s|%s|recovered" % (name, lg, kind), rec])
            for g in ("N", "FF", "SF"):
                means = [c[1] for c in cells[g] if c[0]]
                w.writerow(["c2", "ctl|%s|%s|%s|runsd|%s" % (name, lg, kind, g),
                            statistics.stdev(means) if len(means) > 1 else 0])
        G = groups(E, rng)
        for g in ("N", "FF", "SF"):
            for i, f in enumerate(("n", "mean", "lo", "hi", "sd")):
                w.writerow(["c2", "voy|%s|%s|all|%s|%s" % (name, lg, g, f), G[g][i]])
        for lo, hi, lab in ((3, 5, "3-5"), (6, 8, "6-8"), (9, 99, "9-")):
            Es = [e for e in E if lo <= sum(x is not None for x in e[2]) <= hi]
            G = groups(Es, rng)
            for g in ("N", "FF", "SF"):
                for i, f in enumerate(("n", "mean", "lo", "hi", "sd")):
                    w.writerow(["c2", "voy|%s|%s|%s|%s|%s" % (name, lg, lab, g, f), G[g][i]])
        print("done", name, lg, file=sys.stderr, flush=True)


if __name__ == "__main__":
    data, out, part, brace = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
    text = sys.argv[5] if len(sys.argv) > 5 else ""
    out.mkdir(parents=True, exist_ok=True)
    fn = out / ("%s_%s%s.csv" % (part, brace, "_" + text if text else ""))
    with open(fn, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["study", "key", "value"])
        if part == "c":
            part_c(data, brace, w)
        elif part == "cplant":
            part_cplant(data, brace, w)
        else:
            part_c2(data, brace, w, text)
