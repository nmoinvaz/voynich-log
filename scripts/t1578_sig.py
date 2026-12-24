"""T1578 stage 1: independent recount of Parisel's four signatures (standard library only).
usage: python3 -I -B t1578_sig.py DL OUT
"""
import sys, re, math, json, random, os
from collections import Counter

DL = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

MULTI = ["cth", "ckh", "cph", "cfh", "iin", "ch", "sh", "in", "ir", "ee"]


# ---------------------------------------------------------------- parsing
def parse_rf(path, variant):
    """variant: dict(q='drop'|'keep', loci='all'|'P', gap='join'|'split')"""
    pages = []
    cur = None
    for raw in open(path, encoding="latin-1"):
        raw = raw.rstrip("\n")
        if raw.startswith("#") or not raw.strip():
            continue
        m = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if m:
            lang = re.search(r"\$L=(\S)", m.group(2))
            cur = {"page": m.group(1), "lang": lang.group(1) if lang else "?", "lines": []}
            pages.append(cur)
            continue
        m = re.match(r"<(f\w+)\.(\d+)(?:\.\d+)?,([^>]*)>\s+(.*)", raw)
        if not m or cur is None:
            continue
        loc = m.group(3)
        if variant["loci"] == "P" and not loc[1:2] == "P":
            continue
        text = m.group(4)
        text = re.sub(r"\{[^}]*\}", "", text)
        text = re.sub(r"@\d+;", "@", text)
        if variant["gap"] == "split":
            text = text.replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = text.replace(",", "").replace("'", "")
        words = []
        for w in text.split("."):
            w = re.sub(r"[^a-z@?]", "", w)
            if not w:
                continue
            if "?" in w:
                if variant["q"] == "drop":
                    continue
                w = w.replace("?", "")
                if not w:
                    continue
            words.append(w)
        if words:
            cur["lines"].append(words)
    return pages


def graphemes(w):
    out = []
    i = 0
    while i < len(w):
        for u in MULTI:
            if w.startswith(u, i):
                out.append(u)
                i += len(u)
                break
        else:
            out.append(w[i])
            i += 1
    return out


def tok_lines(lines, tok):
    return [[tok(w) for w in ln] for ln in lines]


# ---------------------------------------------------------------- measures
def classes(tl):
    ini, fin = Counter(), Counter()
    for ln in tl:
        for g in ln:
            ini[g[0]] += 1
            fin[g[-1]] += 1
    cls = {}
    for g in sorted(set(ini) | set(fin)):
        a, b = ini[g], fin[g]
        if a >= 2 * b and a > 0:
            cls[g] = "S"
        elif b >= 2 * a and b > 0:
            cls[g] = "E"
        else:
            cls[g] = "A"
    return ini, fin, cls


def e2s(tl, cls):
    n = k = 0
    for ln in tl:
        for a, b in zip(ln, ln[1:]):
            n += 1
            if cls[a[-1]] == "E" and cls[b[0]] == "S":
                k += 1
    return (100.0 * k / n if n else 0.0), n


def mi(tl, order=1):
    pairs = Counter()
    for ln in tl:
        for a, b in zip(ln, ln[1:]):
            pairs[(tuple(a[-order:]), tuple(b[:order]))] += 1
    n = sum(pairs.values())
    if n == 0:
        return 0.0
    pc, pt = Counter(), Counter()
    for (c, t), v in pairs.items():
        pc[c] += v
        pt[t] += v
    s = 0.0
    for (c, t), v in sorted(pairs.items()):
        s += v / n * math.log2((v / n) / ((pc[c] / n) * (pt[t] / n)))
    return s


def mi_shuffled(tl, order, rng, reps):
    vals = []
    for _ in range(reps):
        sh = []
        for ln in tl:
            l2 = list(ln)
            rng.shuffle(l2)
            sh.append(l2)
        vals.append(mi(sh, order))
    m = sum(vals) / len(vals)
    sd = (sum((v - m) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
    return m, sd / len(vals) ** 0.5


def extremes_full(ini, fin):
    se = sorted((g, ini[g], fin[g]) for g in ini if ini[g] / (fin[g] + 1) > 100)
    ee = sorted((g, ini[g], fin[g]) for g in fin if fin[g] / (ini[g] + 1) > 100)
    return se, ee


def extremes_sample(ini, fin, m):
    se = sorted(g for g in ini if ini[g] >= m and fin[g] == 0)
    ee = sorted(g for g in fin if fin[g] >= m and ini[g] == 0)
    return se, ee


def shape(counts):
    cs = sorted((c for c in counts if c > 0), reverse=True)
    n = len(cs)
    if n < 3:
        return 0.0, 0.0
    mean = sum(cs) / n
    sd = (sum((c - mean) ** 2 for c in cs) / n) ** 0.5
    cv = sd / mean
    xs = [math.log(i + 1) for i in range(n)]
    ys = [math.log(c) for c in cs]
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    syy = sum((y - my) ** 2 for y in ys)
    r2 = (sxy * sxy) / (sxx * syy) if sxx * syy > 0 else 0.0
    return r2, cv


def shape_variant(ini, fin, var):
    if var == "pooled":
        keys = sorted(set(ini) | set(fin))
        return shape([ini[g] + fin[g] for g in keys])
    if var == "start":
        return shape(list(ini.values()))
    return shape(list(fin.values()))


def sig_all(tl, order, shape_var, cv_cut, min_count):
    ini, fin, cls = classes(tl)
    es, npairs = e2s(tl, cls)
    m = mi(tl, order)
    r2, cv = shape_variant(ini, fin, shape_var)
    se, ee = extremes_sample(ini, fin, min_count)
    return {"es": es, "mi": m, "r2": r2, "cv": cv, "se": len(se), "ee": len(ee), "pairs": npairs}


def score(vals, dialect, cv_cut=1.0):
    es_lo, es_hi, mi_lo = (56, 86, 0.29) if dialect == "A" else (50, 79, 0.25)
    s1 = es_lo <= vals["es"] <= es_hi
    s2 = vals["se"] >= 1 and vals["ee"] >= 1
    s3 = vals["mi"] >= mi_lo
    s4 = vals["cv"] >= cv_cut
    return [int(s1), int(s2), int(s3), int(s4)]


# ---------------------------------------------------------------- loaders
def load_bible(name):
    txt = open(os.path.join(DL, "bible", name + ".xml"), encoding="utf-8").read()
    lines = []
    for m in re.finditer(r"<seg [^>]*type='verse'>(.*?)</seg>", txt, re.S):
        ws = re.findall(r"[^\W\d_]+", m.group(1).lower())
        if ws:
            lines.append(ws)
    return lines


def load_timm(path):
    lines = []
    for ln in open(path, encoding="utf-8"):
        if ln.startswith("#") or not ln.strip():
            continue
        lines.append(ln.split())
    return lines


def take_words(lines, start, n):
    out, k = [], 0
    pos = 0
    for ln in lines:
        if pos + len(ln) <= start:
            pos += len(ln)
            continue
        a = max(0, start - pos)
        seg = ln[a:]
        pos += len(ln)
        need = n - k
        seg = seg[:need]
        if seg:
            out.append(seg)
            k += len(seg)
        if k >= n:
            break
    return out if k >= n else None


def flat_len(lines):
    return sum(len(l) for l in lines)


def blocks(lines, n):
    allw = flat_len(lines)
    res = []
    s = 0
    while s + n <= allw:
        res.append(take_words(lines, s, n))
        s += n
    return res


# ---------------------------------------------------------------- run
def main():
    out = {}
    rf = os.path.join(DL, "ivtff", "RF1b-e.txt")

    # ----- corpus variants
    out["corpus_variants"] = {}
    for q in ("drop", "keep"):
        for loci in ("all", "P"):
            for gap in ("join", "split"):
                pg = parse_rf(rf, {"q": q, "loci": loci, "gap": gap})
                nw = sum(len(l) for p in pg for l in p["lines"])
                nl = sum(len(p["lines"]) for p in pg)
                out["corpus_variants"]["q=%s,loci=%s,gap=%s" % (q, loci, gap)] = {"words": nw, "lines": nl}
    base = {"q": "drop", "loci": "all", "gap": "join"}
    pages = parse_rf(rf, base)
    A = [l for p in pages if p["lang"] == "A" for l in p["lines"]]
    B = [l for p in pages if p["lang"] == "B" for l in p["lines"]]
    ALL = [l for p in pages for l in p["lines"]]
    out["dialect_words"] = {"A": flat_len(A), "B": flat_len(B), "all": flat_len(ALL),
                            "A_pages": sum(1 for p in pages if p["lang"] == "A"),
                            "B_pages": sum(1 for p in pages if p["lang"] == "B")}

    # ----- calibration on full text, every variant
    cal = {}
    for name, lines in (("A", A), ("B", B), ("all", ALL)):
        tl = tok_lines(lines, graphemes)
        ini, fin, cls = classes(tl)
        es, npairs = e2s(tl, cls)
        se, ee = extremes_full(ini, fin)
        c = {"words": flat_len(lines), "lines": len(lines), "es": round(es, 1), "pairs": npairs,
             "n_S": sum(1 for v in cls.values() if v == "S"), "n_E": sum(1 for v in cls.values() if v == "E"),
             "n_A": sum(1 for v in cls.values() if v == "A"), "n_graphemes": len(cls),
             "Se": [list(x) for x in se], "Ee": [list(x) for x in ee]}
        c["polarization"] = round((c["n_S"] + c["n_E"]) / c["n_graphemes"], 3)
        for o in (1, 2, 3):
            c["mi_n%d" % o] = round(mi(tl, o), 4)
        rng = random.Random(1578)
        for o in (1,):
            m, sem = mi_shuffled(tl, o, rng, 20)
            c["mi_shuf_n%d" % o] = [round(m, 4), round(sem, 4)]
        for v in ("pooled", "start", "end"):
            r2, cv = shape_variant(ini, fin, v)
            c["shape_" + v] = [round(r2, 3), round(cv, 2)]
        cal[name] = c
    out["calibration"] = cal

    # ----- Voynich blocks
    TOK = graphemes
    res = {}
    cuts = (0.8, 1.0, 1.2, 1.4)
    for N in (200, 1000):
        for dname, lines in (("A", A), ("B", B)):
            bl = blocks(lines, N)
            rows = []
            for b in bl:
                tl = tok_lines(b, TOK)
                v = sig_all(tl, 1, "pooled", 1.0, 5)
                rows.append(v)
            res["voy_%s_%d" % (dname, N)] = rows
    out["voynich_blocks_raw"] = res
    json.dump(out, open(os.path.join(OUT, "stage1_calibration.json"), "w"), sort_keys=True, indent=1)


main()
