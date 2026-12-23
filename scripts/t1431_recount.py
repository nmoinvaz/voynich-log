"""T1431: independent recount of T106's Voynich last-symbol info and coupling kept across lines.
Standard library only. Usage: python3 -I -B t1431_recount.py ZL3b-n.txt OUTDIR [brace_mode] [options]"""
import sys, re, math, random, collections, os

UNIT = re.compile(r"(?:cth|ckh|cph|cfh|ch|sh|@\d+;|.)'*")


def load(path, brace="delete", gap="join", comma="split", unitset="ligs"):
    """Return pages: list of dict(id, lang, paras=[[line_words,...],...]); line_words = list of unit lists."""
    pages = []
    cur = None
    para = None
    for raw in open(path, encoding="latin-1"):
        raw = raw.rstrip("\n")
        h = re.match(r"<(f\d+[rv]\d*)>\s+<!(.*)>", raw)
        if h:
            m = re.search(r"\$L=(\S)", h.group(2))
            cur = {"id": h.group(1), "lang": m.group(1) if m else "?", "paras": []}
            pages.append(cur)
            para = None
            continue
        m = re.match(r"<(f\d+[rv]\d*)\.(\d+),([@+*=&-])(P\w)>\s+(.*)", raw)
        if not m or cur is None:
            continue
        mark, text = m.group(3), m.group(5)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        if gap == "split":
            text = text.replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        if brace == "delete":
            text = re.sub(r"\{[^}]*\}", "", text)
        else:
            text = text.replace("{", "").replace("}", "")
        seps = r"[.,]" if comma == "split" else r"[.]"
        if comma == "join":
            text = text.replace(",", "")
        words = [w for w in re.split(seps, text) if w]
        if mark in "@*" or para is None:
            para = []
            cur["paras"].append(para)
        para.append([UNIT.findall(w) for w in words])
    return pages


def H(counter):
    n = sum(counter.values())
    return -sum(c / n * math.log2(c / n) for c in counter.values() if c)


def mi(pairs):
    n = len(pairs)
    cx, cy, cxy = collections.Counter(), collections.Counter(), collections.Counter()
    for x, y in pairs:
        cx[x] += 1
        cy[y] += 1
        cxy[(x, y)] += 1
    return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in cxy.items())


def lines_of(pages, lang, minw):
    out = []
    for p in pages:
        if p["lang"] != lang:
            continue
        for para in p["paras"]:
            out.append([ln for ln in para if len(ln) >= 1])
    # keep paragraph structure; filter lines by word count afterwards
    return out


def filt(paras, minw):
    return [[ln for ln in para if len(ln) >= minw] for para in paras]


def pos_info(paras, which):
    xs = []
    for para in paras:
        for ln in para:
            n = len(ln)
            for i, w in enumerate(ln):
                place = 0 if i == 0 else (2 if i == n - 1 else 1)
                g = w[0] if which == "first" else w[-1]
                xs.append((place, g))
    ent = H(collections.Counter(g for _, g in xs))
    return mi(xs) / ent, len(xs)


def pairs_within(paras):
    out = []
    for para in paras:
        for ln in para:
            for a, b in zip(ln, ln[1:]):
                out.append((a[-1], b[0]))
    return out


def pairs_across(paras):
    out = []
    for para in paras:
        for l1, l2 in zip(para, para[1:]):
            out.append((l1[-1][-1], l2[0][0]))
    return out


def shuffled_mi(pairs, rng):
    ys = [y for _, y in pairs]
    rng.shuffle(ys)
    return mi([(x, y) for (x, _), y in zip(pairs, ys)])


def coupling(paras, draws, seed):
    w, a = pairs_within(paras), pairs_across(paras)
    rng = random.Random(seed)
    n = len(a)
    ex_a = []
    ex_w = []
    ratios = []
    mi_a = mi(a)
    for _ in range(draws):
        s = rng.sample(w, n)
        ea = mi_a - shuffled_mi(a, rng)
        ew = mi(s) - shuffled_mi(s, rng)
        ex_a.append(ea)
        ex_w.append(ew)
        ratios.append(ea / ew)
    mean = lambda v: sum(v) / len(v)
    sd = lambda v: math.sqrt(sum((x - mean(v)) ** 2 for x in v) / (len(v) - 1))
    return dict(n_within=len(w), n_across=n, ex_within=mean(ex_w), ex_across=mean(ex_a),
                ratio_of_means=mean(ex_a) / mean(ex_w), mean_ratio=mean(ratios), sd_ratio=sd(ratios),
                se_ratio=sd(ratios) / math.sqrt(draws), sd_within=sd(ex_w), sd_across=sd(ex_a))


if __name__ == "__main__":
    path, out = sys.argv[1], sys.argv[2]
    draws = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    os.makedirs(out, exist_ok=True)
    rows = []
    for brace in ("delete", "keep"):
        for gap in ("join", "split"):
            pages = load(path, brace=brace, gap=gap)
            for lang in "AB":
                paras = [para for p in pages if p["lang"] == lang for para in p["paras"]]
                for minw in (1, 2, 3):
                    f = filt(paras, minw)
                    f = [p for p in f if p]
                    nl = sum(len(p) for p in f)
                    nw = sum(len(l) for p in f for l in p)
                    lf, nt = pos_info(f, "last")
                    ff, _ = pos_info(f, "first")
                    na = len(pairs_across(f))
                    rows.append((brace, gap, lang, minw, nl, nw, round(nw / nl, 2), na, len(pairs_within(f)), "%.6f" % lf, "%.6f" % ff))
    with open(os.path.join(out, "lines.csv"), "w") as fh:
        fh.write("brace,gap,lang,minwords,lines,words,words_per_line,across_pairs,within_pairs,last_info,first_info\n")
        for r in rows:
            fh.write(",".join(map(str, r)) + "\n")
    print(open(os.path.join(out, "lines.csv")).read())
