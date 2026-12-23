#!/usr/bin/env python3
"""T1430 independent recount of T129. usage: t1430_recount.py ZL3b-n.txt OUTDIR [ndraws]"""
import sys, re, math, random, itertools, csv

TRI = ("cth", "ckh", "cph", "cfh")
DI = ("ch", "sh")


def glyph_len(w, apos_glyph):
    n = i = 0
    while i < len(w):
        t = w[i:i + 3]
        if t in TRI:
            i += 3
        elif w[i:i + 2] in DI:
            i += 2
        elif w[i] == "@":
            j = w.find(";", i)
            i = j + 1
        elif w[i] == "'":
            i += 1
            if not apos_glyph:
                continue
        else:
            i += 1
        n += 1
    return n


def load(path):
    pages = []  # (lang, [line text])
    cur = None
    for raw in open(path, encoding="latin-1"):
        raw = raw.rstrip("\n")
        if raw.startswith("#") or not raw.strip():
            continue
        m = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if m:
            lm = re.search(r"\$L=(\S)", m.group(2))
            cur = [lm.group(1) if lm else None, []]
            pages.append(cur)
            continue
        m = re.match(r"<f[^.>]+\.[^>]*>\s*(.*)", raw)
        if m and cur is not None:
            cur[1].append(m.group(1))
    return pages


def clean(t, alt_second, brace_keep, comma_sep):
    t = re.sub(r"<[%$]>|<![^>]*>", "", t)
    t = t.replace("<->", ".").replace("<~>", ".")
    # nested braces inside [a:b]: resolve [..:..] first (flat, innermost brackets)
    def br(m):
        a, b = m.group(1), m.group(2)
        return b if alt_second else a
    for _ in range(3):
        t = re.sub(r"\[([^\[\]:]*):([^\[\]:]*)\]", br, t)
    if brace_keep:
        t = t.replace("{", "").replace("}", "")
    else:
        t = re.sub(r"\{[^{}]*\}", "", t)
    t = re.sub(r"<[^>]*>", "", t)
    seps = r"[.]|[,]" if comma_sep else r"[.]"
    words = re.split(seps, t)
    if not comma_sep:
        words = [w.replace(",", "") for w in words]
    return [w for w in words if w]


def series(pages, lang, alt_second, brace_keep, comma_sep, q_drop, apos_glyph):
    out = []
    for lg, lines in pages:
        if lg != lang:
            continue
        for t in lines:
            for w in clean(t, alt_second, brace_keep, comma_sep):
                if q_drop and "?" in w:
                    continue
                n = glyph_len(w, apos_glyph)
                if n > 0:
                    out.append(n)
    return out


def scales(kind):
    if kind == "pow2":
        return [4, 8, 16, 32, 64, 128, 256]
    per = {"oct4": 4, "oct2": 2}[kind]
    s = set()
    for k in range(0, 6 * per + 1):
        s.add(int(round(4 * 2 ** (k / per))))
    return sorted(x for x in s if x <= 256)


def fluct(y, s, ends, meanrms):
    nw = len(y) // s
    starts = [k * s for k in range(nw)]
    wins = [(a, s) for a in starts]
    if ends:
        off = len(y) - nw * s
        wins += [(off + k * s, s) for k in range(nw)]
    tot = 0.0
    cnt = 0
    xs = list(range(s))
    xm = (s - 1) / 2
    sxx = sum((x - xm) ** 2 for x in xs)
    for a, _ in wins:
        seg = y[a:a + s]
        ym = sum(seg) / s
        sxy = sum((x - xm) * (v - ym) for x, v in zip(xs, seg))
        b = sxy / sxx
        ss = sum((v - ym - b * (x - xm)) ** 2 for x, v in zip(xs, seg)) / s
        tot += math.sqrt(ss) if meanrms else ss
        cnt += 1
    return tot / cnt if meanrms else math.sqrt(tot / cnt)


def dfa(x, kind="pow2", ends=False, meanrms=False):
    m = sum(x) / len(x)
    y = list(itertools.accumulate(v - m for v in x))
    sc = scales(kind)
    lx = [math.log(s) for s in sc]
    ly = [math.log(fluct(y, s, ends, meanrms)) for s in sc]
    n = len(sc)
    mx, my = sum(lx) / n, sum(ly) / n
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def main():
    path, out = sys.argv[1], sys.argv[2]
    nd = int(sys.argv[3]) if len(sys.argv) > 3 else 400
    pages = load(path)
    rows = []
    # grid over parse conventions, baseline first
    cells = []
    for alt, bk, cs, qd, ap in itertools.product((0, 1), (0, 1), (1, 0), (0, 1), (0, 1)):
        cells.append((alt, bk, cs, qd, ap))
    base = (0, 0, 1, 0, 0)
    cells.remove(base)
    cells.insert(0, base)
    with open(out + "/grid_parse.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["alt_second", "brace_kept", "comma_sep", "q_dropped", "apos_glyph",
                    "nA", "nB", "alphaA", "alphaB"])
        for c in cells:
            sa = series(pages, "A", *c)
            sb = series(pages, "B", *c)
            w.writerow(list(c) + [len(sa), len(sb), "%.3f" % dfa(sa), "%.3f" % dfa(sb)])
    # baseline detail and dfa variants
    sa = series(pages, "A", *base)
    sb = series(pages, "B", *base)
    with open(out + "/grid_dfa.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["scales", "ends", "meanrms", "alphaA", "alphaB"])
        for kind in ("pow2", "oct2", "oct4"):
            for ends in (0, 1):
                for mr in (0, 1):
                    w.writerow([kind, ends, mr, "%.4f" % dfa(sa, kind, bool(ends), bool(mr)),
                                "%.4f" % dfa(sb, kind, bool(ends), bool(mr))])
    # shuffles of baseline A
    rng = random.Random(1430)
    vals = []
    x = list(sa)
    for _ in range(nd):
        rng.shuffle(x)
        vals.append(dfa(x))
    mu = sum(vals) / nd
    sd = math.sqrt(sum((v - mu) ** 2 for v in vals) / (nd - 1))
    with open(out + "/shuffle.txt", "w") as f:
        f.write("draws %d\nmean %.5f\nsd_one_draw %.5f\nse %.5f\n" % (nd, mu, sd, sd / math.sqrt(nd)))
    with open(out + "/baseline.txt", "w") as f:
        f.write("nA %d\nnB %d\nalphaA %.5f\nalphaB %.5f\n" % (len(sa), len(sb), dfa(sa), dfa(sb)))


main()
