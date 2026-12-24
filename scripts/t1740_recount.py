"""T1740 blind recount of T434c, following results/t1740/plan.md."""
import math, random, re, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

LOG = Path.home() / "Source/voynich-log/dl"
NAIBBE = Path.home() / "Source/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt"
TIMM = LOG / "timm_gen/repo/executable/generate/generated_text.txt"
SEEDS, BOOT = 20, 1000


def glyph(w):
    for g in ("cth", "ckh", "cph", "cfh", "ch", "sh"):
        if w.startswith(g):
            return g
    return w[0]


def clean(text):
    text = re.sub(r"<!.*?>", "", text).replace("<%>", "").replace("<$>", "").replace("<~>", ".")
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    return text.replace("{", "").replace("}", "").replace("'", "").lower()


def words(seg):
    return [w if re.fullmatch("[a-z]+", w) else None for w in re.split(r"[.,]", seg.strip()) if w]


def load(name):
    pages, labels, page, para_open = [], [], None, False
    for line in (LOG / "ivtff" / name).read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f\w+)>\s+<!(.*)>", line)
        if head:
            lang = re.search(r"\$L=(\w)", head.group(2))
            page = {"id": head.group(1), "lang": lang.group(1) if lang else "", "lines": []}
            pages.append(page)
            continue
        locus = re.match(r"<f\w+\.\w+,.(\w)\w?[^>]*>\s+(.*)", line)
        if not locus:
            continue
        kind, text = locus.group(1), locus.group(2)
        if kind == "L":
            labels += [(page["id"], w) for w in words(clean(text.replace("<->", "."))) if w]
        elif kind == "P":
            first = "<%>" in text
            page["lines"].append((first, [words(clean(s)) for s in text.split("<->")]))
    return [p for p in pages if p["lines"]], labels


def classes(lines):
    out = {"LS": [], "PG": [], "MID": []}
    for first, segs in lines:
        for i, seg in enumerate(segs):
            for j, w in enumerate(seg):
                if w is None:
                    continue
                if i and j == 0:
                    out["PG"].append(w)
                elif i == 0 and j == 0:
                    if not first:
                        out["LS"].append(w)
                    else:
                        out["MID"].append(w)
                else:
                    out["MID"].append(w)
    return out


def table(num, den, alpha):
    a, b = Counter(map(glyph, num)), Counter(map(glyph, den))
    na, nb = len(num) + 0.5 * len(alpha), len(den) + 0.5 * len(alpha)
    return {g: math.log((a[g] + 0.5) / na) - math.log((b[g] + 0.5) / nb) for g in alpha}


def mean(xs):
    return sum(xs) / len(xs)


def pct(xs, q):
    xs = sorted(xs)
    k = (len(xs) - 1) * q
    lo = int(k)
    return xs[lo] + (xs[min(lo + 1, len(xs) - 1)] - xs[lo]) * (k - lo)


def rows_for(pages_cls, score):
    """(n_pg, d_pg, d_ls) per page; score(page_index, cls, word) may return None."""
    rows = []
    for i, c in pages_cls:
        v = {k: [x for x in (score(i, k, w) for w in c[k]) if x is not None] for k in c}
        if all(v.values()):
            m = mean(v["MID"])
            rows.append((len(v["PG"]), mean(v["PG"]) - m, mean(v["LS"]) - m))
    return rows


def point(rows):
    n = sum(r[0] for r in rows)
    pg = sum(r[0] * r[1] for r in rows) / n
    ls = sum(r[0] * r[2] for r in rows) / n
    return pg, ls, pg / ls if ls else float("nan"), n


def boot(rows, seed):
    rng = random.Random(seed)
    terms = [(n * a, n * b) for n, a, b in rows]
    pgs, rs = [], []
    for _ in range(BOOT):
        pick = rng.choices(range(len(terms)), k=len(terms))
        a = sum(terms[i][0] for i in pick)
        b = sum(terms[i][1] for i in pick)
        n = sum(rows[i][0] for i in pick)
        pgs.append(a / n)
        rs.append(a / b if b else float("nan"))
    return pct(pgs, .025), pct(pgs, .975), pct(rs, .025), pct(rs, .975)


OUT = []


def emit(name, value, se=None):
    if isinstance(value, float):
        value = f"{value:.6f}"
    OUT.append(f"{name},{value},{'' if se is None else f'{se:.6f}'}")


def report(tag, make_rows, random_rows=False):
    """Seed 0 is the reported value; the SD over SEEDS seeds is its standard error."""
    runs = []
    for seed in range(SEEDS):
        rows = make_rows(seed)
        pg, ls, r, n = point(rows)
        runs.append((pg, ls, r, *boot(rows, 1000 + seed)))
        if seed == 0:
            emit(f"{tag} pages", len(rows))
            emit(f"{tag} PG_tokens", n)
    names = ["D_PG", "D_LS", "R", "D_PG_lo", "D_PG_hi", "R_lo", "R_hi"]
    for k, name in enumerate(names):
        se = statistics.stdev(x[k] for x in runs) if random_rows or k >= 3 else None
        emit(f"{tag} {name}", runs[0][k], se)


def generator_lines(path):
    lines = []
    for line in path.read_text().splitlines():
        if line.startswith("#") or "=" in line:
            continue
        ws = [w for w in re.split(r"[.,\s]+", line.strip().lower()) if re.fullmatch("[a-z]+", w)]
        if ws:
            lines.append(ws)
    return lines


def run(ed, fname):
    pages, labels = load(fname)
    cls = [classes(p["lines"]) for p in pages]
    allw = [w for c in cls for k in c for w in c[k]] + [w for _, w in labels]
    alpha = sorted({glyph(w) for w in allw})
    pool = {h: {k: [w for i, c in enumerate(cls) if i % 2 == h for w in c[k]] for k in ("LS", "PG", "MID")}
            for h in (0, 1)}
    lab_half = {h: [] for h in (0, 1)}
    index = {p["id"]: i for i, p in enumerate(pages)}
    half_of = {}
    n = 0
    for line in (LOG / "ivtff" / fname).read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f\w+)>\s", line)
        if head:
            pid = head.group(1)
            # a label-only page takes the parity of the paragraph pages before it
            half_of[pid] = index[pid] % 2 if pid in index else n % 2
            n += pid in index
    for pid, w in labels:
        lab_half[half_of[pid]].append(w)
    s = {h: table(pool[1 - h]["LS"], pool[1 - h]["MID"], alpha) for h in (0, 1)}
    s_lab = {h: table(lab_half[1 - h], pool[1 - h]["MID"], alpha) for h in (0, 1)}
    stem = [i for i, c in enumerate(cls) if c["PG"]]
    for k in ("LS", "PG", "MID"):
        emit(f"{ed} tokens_all {k}", sum(len(c[k]) for c in cls))
        emit(f"{ed} tokens_stem {k}", sum(len(cls[i][k]) for i in stem))
    emit(f"{ed} stem_pages", len(stem))
    emit(f"{ed} label_words", len(labels))

    def score(i, k, w):
        return s[i % 2][glyph(w)]

    real = [(i, cls[i]) for i in stem]
    for sub in ("all", "A", "B"):
        sel = [(i, c) for i, c in real if sub == "all" or pages[i]["lang"] == sub]
        report(f"{ed} voynich_{sub}", lambda seed, sel=sel: rows_for(sel, score))

    def swapped(seed, src, share):
        rng = random.Random(seed)
        out = []
        for i, c in real:
            pg = list(c["PG"])
            if c[src]:
                k = int(len(pg) * share + rng.random()) if share < 1 else len(pg)
                for j in rng.sample(range(len(pg)), k):
                    pg[j] = rng.choice(c[src])
            out.append((i, {**c, "PG": pg}))
        return rows_for(out, score)

    report(f"{ed} positive", lambda seed: swapped(seed, "LS", 0.5), True)
    report(f"{ed} negative", lambda seed: swapped(seed, "MID", 1), True)

    for name, path in (("naibbe", NAIBBE), ("timm", TIMM)):
        glines = generator_lines(path)
        stream = [w for l in glines for w in l]
        emit(f"{ed} {name} source_words", len(stream))
        pos, poured = 0, []
        for i in stem:
            lines = []
            for first, segs in pages[i]["lines"]:
                new = []
                for seg in segs:
                    new.append([None if w is None else stream[(pos + j) % len(stream)] for j, w in enumerate(seg)])
                    pos += len(seg)
                lines.append((first, new))
            poured.append((i, classes(lines)))
        report(f"{ed} {name}", lambda seed, poured=poured: rows_for(poured, score))
        full = table([w for c in cls for w in c["LS"]], [w for c in cls for w in c["MID"]], alpha)
        first = [full.get(glyph(l[0]), 0.0) for l in glines]
        rest = [full.get(glyph(w), 0.0) for l in glines for w in l[1:]]
        emit(f"{ed} {name} own_D_LS", mean(first) - mean(rest))

    # given the rest of the word
    rest_scores = {h: defaultdict(list) for h in (0, 1)}
    for i, c in enumerate(cls):
        for w in c["MID"]:
            for h in (0, 1):
                rest_scores[h][w[len(glyph(w)):]].append(s[h][glyph(w)])
    expect = {h: {r: mean(v) for r, v in rest_scores[h].items()} for h in (0, 1)}

    def given_rest(i, k, w):
        e = expect[i % 2].get(w[len(glyph(w)):])
        return None if e is None else s[i % 2][glyph(w)] - e

    report(f"{ed} given_rest", lambda seed: rows_for(real, given_rest))

    # labels
    def lab(i, k, w):
        return s_lab[i % 2][glyph(w)]

    pg, ls, _, _ = point(rows_for(real, lab))
    own = mean([s_lab[half_of[p] % 2][glyph(w)] for p, w in labels]) - mean(
        [s_lab[i % 2][glyph(w)] for i, c in enumerate(cls) for w in c["MID"]])
    emit(f"{ed} label post_stem_shift", pg)
    emit(f"{ed} label line_start_shift", ls)
    emit(f"{ed} label own_shift", own)
    emit(f"{ed} label R_lab", pg / own)

    # glyph shares
    pooled = {k: [w for c in cls for w in c[k]] for k in ("LS", "PG", "MID")}
    pooled["labels"] = [w for _, w in labels]
    for k, ws in pooled.items():
        cnt = Counter(map(glyph, ws))
        for g in "o ch q sh d y a l s k t cth".split():
            emit(f"{ed} share {k} {g}", cnt[g] / len(ws))
    total = sum(len(cls[i]["PG"]) for i in stem)
    for k in ("LS", "PG", "MID"):
        for g in "o q d y s k t".split():
            v = sum(len(cls[i]["PG"]) * sum(glyph(w) == g for w in cls[i][k]) / len(cls[i][k])
                    for i in stem if cls[i][k])
            emit(f"{ed} weighted_share {k} {g}", v / total)
    for k in ("PG", "MID"):
        ws = pooled[k]
        units = [re.findall("cth|ckh|cph|cfh|ch|sh|.", w) for w in ws]
        gal = {"k", "t", "p", "f", "cth", "ckh", "cph", "cfh"}
        emit(f"{ed} gallows_first2 {k}", sum(bool(gal & set(u[:2])) for u in units) / len(ws))
        o = [u for u in units if u[0] == "o" and len(u) > 1]
        emit(f"{ed} o_then_kt {k}", sum(u[1] in ("k", "t") for u in o) / len(o))


for ed, fname in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
    run(ed, fname)
sys.stdout.write("name,value,se\n" + "\n".join(OUT) + "\n")
