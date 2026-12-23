"""T1549 stage 1: independent recount of T071's R from the stated rule.

usage: python3 -I -B t1549_count.py DL TIMM OUTDIR NAME [NAME ...]
NAME: va vb (Voynich A/B), timm, latin italian german finnish vietnamese, control,
      and variants va_c vb_c va_d vb_d va_s vb_s va_l vb_l viet_tok
Writes OUTDIR/stage1_<NAME>.csv (one row per NAME).
"""
import sys, re, math, random, unicodedata, html, csv, os
from collections import Counter

DL, TIMM, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
NAMES = sys.argv[4:]
NSHUF = 500
NCUT = 30
CUT_SHUF = 50
BIBLE_WORDS = 60000
PAGE_WORDS = 150
TIMM_PAGE_LINES = 29

GLYPH_RE = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|[a-z]")
GLYPH_RE_S = re.compile(r"@\d+;|[a-z]")


def mi_bits(counts):
    n = sum(counts.values())
    if n == 0:
        return 0.0
    px, py = Counter(), Counter()
    for (x, y), c in counts.items():
        px[x] += c
        py[y] += c
    s = 0.0
    for (x, y) in sorted(counts):
        c = counts[(x, y)]
        s += c / n * math.log2(c * n / (px[x] * py[y]))
    return s


def parse_zl(path, lang, brace_keep=True, comma_split=True, line_pairs=False):
    pages = {}
    order = []
    langs = {}
    for ln in open(path, encoding="utf-8", errors="replace"):
        ln = ln.rstrip("\n")
        m = re.match(r"^<(f[^>.]+)>\s+<!\s*(.*)>\s*$", ln)
        if m:
            lm = re.search(r"\$L=(\S)", m.group(2))
            langs[m.group(1)] = lm.group(1) if lm else None
            continue
        m = re.match(r"^<(f[^>]+?)\.(\d+)[a-z0-9]*,([^>]*)>\s+(.*)$", ln)
        if not m:
            continue
        page, locus, text = m.group(1), m.group(3), m.group(4)
        if len(locus) < 2 or locus[1] != "P":
            continue
        t = text.replace("<->", ".").replace("<~>", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        if brace_keep:
            t = t.replace("{", "").replace("}", "")
        else:
            t = re.sub(r"\{[^}]*\}", "", t)
        t = t.replace("'", "")
        if comma_split:
            t = t.replace(",", ".")
        else:
            t = t.replace(",", "")
        words = [w for w in re.split(r"[.\s]+", t) if w and "?" not in w]
        if page not in pages:
            pages[page] = []
            order.append(page)
        pages[page].append(words)
    sel = [p for p in order if langs.get(p) == lang]
    return [pages[p] for p in sel]  # list of pages, each a list of lines (list of words)


def read_bible(name, tok=False):
    s = open(os.path.join(DL, "bible", name), encoding="utf-8").read()
    i = s.find("<body")
    segs = re.findall(r"<seg [^>]*>(.*?)</seg>", s[i:], re.S)
    words = []
    for seg in segs:
        for w in html.unescape(seg).split():
            w = unicodedata.normalize("NFC", w).lower()
            w = "".join(ch for ch in w if ch.isalpha())
            if w:
                words.append(w)
        if len(words) >= BIBLE_WORDS:
            break
    return words[:BIBLE_WORDS]


def chunk_pages(words, size):
    return [[words[i:i + size]] for i in range(0, len(words), size)]


def read_timm(path):
    lines = [l.split() for l in open(path, encoding="utf-8") if not l.startswith("#") and l.strip()]
    pages = []
    for i in range(0, len(lines), TIMM_PAGE_LINES):
        pages.append(lines[i:i + TIMM_PAGE_LINES])
    return pages


def analyse(pages, glyphfn, line_pairs=False, nshuf=NSHUF, seed=12345):
    """pages: list of pages; page = list of lines; line = list of word strings."""
    gid = {}

    def g(w):
        gl = glyphfn(w)
        out = []
        for x in gl:
            if x not in gid:
                gid[x] = len(gid)
            out.append(gid[x])
        return out

    first, last = [], []
    page_slots = []   # per page: list of line lengths (word counts)
    within = Counter()
    nw = 0
    ngl = 0
    nlines = 0
    for pg in pages:
        lens = []
        for line in pg:
            nlines += 1
            cnt = 0
            for w in line:
                ids = g(w)
                if not ids:
                    continue
                cnt += 1
                first.append(ids[0])
                last.append(ids[-1])
                nw += 1
                ngl += len(ids)
                for a, b in zip(ids, ids[1:]):
                    within[(a, b)] += 1
            lens.append(cnt)
        page_slots.append(lens)
    # drop empty words (no glyphs) from consideration: none expected
    K = len(gid) + 1
    # build page index ranges
    ranges = []
    pos = 0
    for lens in page_slots:
        ranges.append((pos, lens))
        pos += sum(lens)

    def pair_counts(perm_by_page):
        c = Counter()
        for (start, lens), perm in zip(ranges, perm_by_page):
            if line_pairs:
                p = 0
                for L in lens:
                    seg = perm[p:p + L]
                    p += L
                    for a, b in zip(seg, seg[1:]):
                        c[last[a] * K + first[b]] += 1
            else:
                for a, b in zip(perm, perm[1:]):
                    c[last[a] * K + first[b]] += 1
        return c

    def mi_from_keyed(c):
        d = Counter()
        for k, v in c.items():
            d[(k // K, k % K)] = v
        return mi_bits(d), d

    ident = [list(range(s, s + sum(l))) for s, l in ranges]
    obs_mi, obs_tab = mi_from_keyed(pair_counts(ident))
    rng = random.Random(seed)
    vals = []
    for _ in range(nshuf):
        perms = []
        for ix in ident:
            p = ix[:]
            rng.shuffle(p)
            perms.append(p)
        c = pair_counts(perms)
        n = sum(c.values())
        px, py = Counter(), Counter()
        for k, v in c.items():
            px[k // K] += v
            py[k % K] += v
        s = 0.0
        for k in sorted(c):
            v = c[k]
            s += v / n * math.log2(v * n / (px[k // K] * py[k % K]))
        vals.append(s)
    mean = sum(vals) / len(vals) if vals else 0.0
    sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / (len(vals) - 1)) if len(vals) > 1 else 0.0
    w1 = mi_bits(within)
    # W2: restrict to finals x initials
    fin = {x for x in last if x >= 0}
    ini = {x for x in first if x >= 0}
    w2 = mi_bits(Counter({k: v for k, v in within.items() if k[0] in fin and k[1] in ini}))
    # W3: cell terms of full within table summed over the edge support
    n = sum(within.values())
    px, py = Counter(), Counter()
    for (x, y), v in within.items():
        px[x] += v
        py[y] += v
    w3 = 0.0
    for cell in sorted(obs_tab):
        v = within.get(cell, 0)
        if v:
            w3 += v / n * math.log2(v * n / (px[cell[0]] * py[cell[1]]))
    return dict(n_pages=len(pages), n_lines=nlines, n_words=nw, n_glyphs=ngl,
                n_edge_pairs=sum(obs_tab.values()), n_within_pairs=n,
                edge_mi=obs_mi, shuf_mean=mean, shuf_sd=sd, n_shuf=nshuf,
                excess=obs_mi - mean, w1=w1, w2=w2, w3=w3)


def letters(w):
    return list(w)


def run(name):
    zl = os.path.join(DL, "ivtff", "ZL3b-n.txt")
    if name.startswith(("va", "vb")):
        lang = "A" if name[1] == "a" else "B"
        suf = name[3:]
        pages = parse_zl(zl, lang, brace_keep=(suf != "d"), comma_split=(suf != "c"))
        fn = (lambda w: GLYPH_RE_S.findall(w)) if suf == "s" else (lambda w: GLYPH_RE.findall(w))
        return analyse(pages, fn, line_pairs=(suf == "l"))
    if name == "timm":
        return analyse(read_timm(TIMM), letters)
    langs = dict(latin="Latin.xml", italian="Italian.xml", german="German.xml",
                 finnish="Finnish.xml", vietnamese="Vietnamese.xml", viet_tok="Vietnamese-tok.xml")
    if name in langs:
        words = read_bible(langs[name])
        return analyse(chunk_pages(words, PAGE_WORDS), letters)
    if name == "control":
        words = read_bible("Latin.xml")
        stream = "".join(words)
        lens = [len(w) for w in words]
        rows = []
        for seed in range(NCUT):
            r = random.Random(seed)
            L = lens[:]
            r.shuffle(L)
            cut, p = [], 0
            for n in L:
                cut.append(stream[p:p + n])
                p += n
            rows.append(analyse(chunk_pages(cut, PAGE_WORDS), letters, nshuf=CUT_SHUF, seed=777 + seed))
        return rows
    raise SystemExit("unknown name " + name)


def fmt(d):
    return {k: ("%.6f" % v if isinstance(v, float) else v) for k, v in d.items()}


if __name__ == "__main__":
    for name in NAMES:
        res = run(name)
        rows = res if isinstance(res, list) else [res]
        path = os.path.join(OUT, "stage1_%s.csv" % name)
        with open(path, "w", newline="") as f:
            keys = ["name", "draw"] + list(rows[0].keys())
            wr = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
            wr.writeheader()
            for i, r in enumerate(rows):
                wr.writerow(dict(name=name, draw=i, **fmt(r)))
        print(name, "done", flush=True)
