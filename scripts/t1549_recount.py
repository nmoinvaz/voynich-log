"""T1549 stage 2: recount of T071 under the conventions read from the reviewed code.

usage: python3 -I -B t1549_recount.py DL TIMM OUTDIR NAME [NAME ...]
NAME: va vb (braces kept, committed loader), va_d vb_d (letters inside braces deleted),
      timm latin italian german finnish vietnamese, control
Own implementation; no import of the reviewed scripts.
"""
import sys, re, math, random, unicodedata, html, csv, os
from collections import Counter

DL, TIMM, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
NAMES = sys.argv[4:]
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
NOWN = 500
NCUT = 30


def mi(pairs):
    n = len(pairs)
    a = Counter(x for x, _ in pairs)
    b = Counter(y for _, y in pairs)
    ab = Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def edge_pairs(pgs, unit):
    return [(unit(p[i])[-1], unit(p[i + 1])[0]) for p in pgs for i in range(len(p) - 1)]


def shuffled(pgs, seed):
    r = random.Random(seed)
    return [r.sample(p, len(p)) for p in pgs]


def coupling(pgs, unit, seeds):
    real = mi(edge_pairs(pgs, unit))
    vals = [mi(edge_pairs(shuffled(pgs, s), unit)) for s in seeds]
    return real, vals


def within(pgs, unit):
    out = []
    for p in pgs:
        for w in p:
            u = unit(w)
            out.extend(zip(u, u[1:]))
    return mi(out)


def mean(v):
    return sum(v) / len(v)


def sd(v):
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def zl_lines(path, brace_keep=True):
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        if brace_keep:
            t = re.sub(r"\{([^}]*)\}", r"\1", t)
        else:
            t = re.sub(r"\{[^}]*\}", "", t)
        t = t.replace(",", ".")
        words = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            out.append((m[1], int(m[2]), lang.get(m[1]), words))
    return out


def voynich_pages(L, brace_keep):
    lines = zl_lines(os.path.join(DL, "ivtff", "ZL3b-n.txt"), brace_keep)
    pg = {}
    nl = 0
    for page, _, lg, words in lines:
        if lg == L:
            pg.setdefault(page, []).extend(words)
            nl += 1
    return list(pg.values()), nl


def bible(fname, cap_words=60000):
    raw = open(os.path.join(DL, "bible", fname), encoding="utf-8").read()
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        cur = []
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in "LM":
                cur.append(ch)
            elif cur:
                words.append("".join(cur))
                cur = []
        if cur:
            words.append("".join(cur))
        if len(words) >= cap_words:
            break
    return words


def pages(units, size=300):
    return [units[i:i + size] for i in range(0, len(units), size)]


def timm():
    return ["".join(TOK.findall(w)) for l in open(TIMM, encoding="utf-8") if not l.startswith("#") for w in l.split()]


def recut(words, seed):
    s = "".join(words)
    rnd = random.Random(seed)
    out, i = [], 0
    lens = [len(w) for w in words]
    while i < len(s):
        k = rnd.choice(lens)
        out.append(s[i:i + k])
        i += k
    return out


def measure(pgs, unit, nl=None):
    real, v5 = coupling(pgs, unit, range(5))
    _, v500 = coupling(pgs, unit, range(100, 100 + NOWN))
    w = within(pgs, unit)
    e5 = real - mean(v5)
    e500 = real - mean(v500)
    nwords = sum(len(p) for p in pgs)
    return dict(n_pages=len(pgs), n_lines=nl if nl is not None else "", n_words=nwords,
                n_glyphs=sum(len(unit(x)) for p in pgs for x in p),
                n_edge_pairs=sum(len(p) - 1 for p in pgs),
                edge_mi=real, shuf5_mean=mean(v5), shuf5_sd=sd(v5), excess5=e5,
                shuf500_mean=mean(v500), shuf500_sd=sd(v500), excess500=e500,
                within=w, R5=e5 / w, R500=e500 / w)


def run(name):
    if name in ("va", "vb", "va_d", "vb_d"):
        pgs, nl = voynich_pages(name[1].upper(), brace_keep=not name.endswith("_d"))
        return [measure(pgs, TOK.findall, nl)]
    if name == "timm":
        return [measure(pages(timm()), TOK.findall)]
    langs = dict(latin="Latin.xml", italian="Italian.xml", german="German.xml",
                 finnish="Finnish.xml", vietnamese="Vietnamese.xml")
    if name in langs:
        return [measure(pages(bible(langs[name])[:30000]), list)]
    if name == "control":
        base = bible("Latin.xml")[:30000]
        rows = []
        for seed in range(NCUT):
            pgs = pages(recut(base, seed))
            real, v5 = coupling(pgs, list, range(5))
            w = within(pgs, list)
            e = real - mean(v5)
            rows.append(dict(n_pages=len(pgs), n_lines="", n_words=sum(len(p) for p in pgs),
                             n_glyphs=sum(len(x) for p in pgs for x in p),
                             n_edge_pairs=sum(len(p) - 1 for p in pgs), edge_mi=real,
                             shuf5_mean=mean(v5), shuf5_sd=sd(v5), excess5=e,
                             shuf500_mean="", shuf500_sd="", excess500="", within=w, R5=e / w, R500=""))
        return rows
    raise SystemExit("unknown name " + name)


if __name__ == "__main__":
    for name in NAMES:
        rows = run(name)
        with open(os.path.join(OUT, "stage2_%s.csv" % name), "w", newline="") as f:
            keys = ["name", "draw"] + list(rows[0].keys())
            wr = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
            wr.writeheader()
            for i, r in enumerate(rows):
                wr.writerow(dict(name=name, draw=i, **{k: ("%.8f" % v if isinstance(v, float) else v) for k, v in r.items()}))
        print(name, "done", flush=True)
