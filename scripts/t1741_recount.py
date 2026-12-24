"""Recount of T434e: stem gaps as line starts and line ends. See results/t1741/plan.md.
Usage: t1741_recount.py OUT.json [--braces delete]"""
import json, math, random, re, sys
from pathlib import Path

HOME = Path.home()
IVTFF = HOME / "Source/voynich-log/dl/ivtff"
NAIBBE = HOME / "Source/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt"
TIMM = HOME / "Source/voynich-log/dl/timm_gen/repo/executable/generate/generated_text.txt"
EDITIONS = (("ZL", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))
DRAWS, SEEDS = 1000, 200
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
LS, PG, LE, PRE, MID = 1, 2, 4, 8, 16
CLASSES = (("LS", LS, 0), ("PG", PG, 0), ("MIDs", MID, 0), ("LE", LE, -1), ("PRE", PRE, -1), ("MIDe", MID, -1))


def clean(text, braces):
    text = re.sub(r"<![^>]*>|<%>|<\$>", "", text)
    text = text.replace("<~>", ".")
    text = re.sub(r"\[([^:\]]*)[^\]]*\]", r"\1", text)
    text = re.sub(r"\{[^}]*\}", "", text) if braces == "delete" else text.replace("{", "").replace("}", "")
    return re.sub(r"@\d+;", "?", text)


def load(name, braces):
    """pages: [(folio, vars, lines)]; a line is a list of gap-separated segments of words."""
    pages = []
    for raw in (IVTFF / name).read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f\w+)>\s*(.*)", raw)
        if head:
            pages.append((head[1], dict(re.findall(r"\$(\w)=(\w+)", head[2])), []))
            continue
        locus = re.match(r"<f\w+\.\w+,.(\w)\w*(?:;\w)?>\s*(.*)", raw)
        if not locus or locus[1] != "P":
            continue
        segments = []
        for part in clean(locus[2], braces).split("<->"):
            words = [tuple(GLYPH.findall(w)) for w in re.split(r"[.,\s]+", part) if w]
            if words:
                segments.append(words)
        if segments:
            pages[-1][2].append(segments)
    return [p for p in pages if p[2]]


def tag(lines):
    out = []
    for segments in lines:
        line = []
        for i, seg in enumerate(segments):
            for j, word in enumerate(seg):
                flag = (PG if i and j == 0 else 0) | (PRE if i < len(segments) - 1 and j == len(seg) - 1 else 0)
                line.append([word, flag])
        line[0][1] |= LS
        line[-1][1] |= LE
        for item in line:
            item[1] = item[1] or MID
        out.extend((w, f) for w, f in line)
    return out


def vectors(tokens, index):
    k = len(index)
    v = [0] * (6 * k)
    for word, flag in tokens:
        for n, (_, bit, pos) in enumerate(CLASSES):
            if flag & bit and word[pos] != "?":
                v[n * k + index[word[pos]]] += 1
    return v


def measure(total, k):
    c = [total[n * k:(n + 1) * k] for n in range(6)]
    out = []
    for line, gap, mid in ((c[0], c[1], c[2]), (c[3], c[4], c[5])):
        nl, nm = sum(line) + 0.5 * k, sum(mid) + 0.5 * k
        s = [math.log((a + 0.5) / nl) - math.log((b + 0.5) / nm) for a, b in zip(line, mid)]
        base = sum(map(float.__mul__, s, map(float, mid))) / sum(mid)
        d = lambda x: sum(map(float.__mul__, s, map(float, x))) / sum(x) - base
        out.append(d(gap) / d(line))
    return out[0], out[1], out[0] - out[1]


def total_of(vecs):
    return list(map(sum, zip(*vecs)))


def percentile(values, q):
    values = sorted(values)
    x = q * (len(values) - 1)
    i = int(x)
    return values[i] + (values[min(i + 1, len(values) - 1)] - values[i]) * (x - i)


def bootstrap(vecs, stat, seed):
    rng = random.Random(seed)
    draws = []
    while len(draws) < DRAWS:
        try:
            draws.append(stat(total_of(rng.choices(vecs, k=len(vecs)))))
        except ZeroDivisionError:  # a draw with no stem-side word at all
            pass
    return [(percentile(col, 0.025), percentile(col, 0.975)) for col in zip(*draws)]


def sd(values):
    m = sum(values) / len(values)
    return math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1))


def plant(pages, p_start, p_end, foreign, rng):
    """pages: tagged token lists. Swap stem-side words for mid-line words, then plant line words."""
    pools = [{bit: [w for w, f in page if f & bit] for bit in (LS, LE, MID)} for page in pages]
    whole = {bit: [(i, w) for i, pool in enumerate(pools) for w in pool[bit]] for bit in (LS, LE)}
    out = []
    for i, page in enumerate(pages):
        def donor(bit):
            if not foreign:
                return rng.choice(pools[i][bit]) if pools[i][bit] else None
            while True:
                j, w = rng.choice(whole[bit])
                if j != i:
                    return w
        new = []
        for word, flag in page:
            start, end = word, word
            if flag & PG:
                start = rng.choice(pools[i][MID]) if pools[i][MID] else word
            if flag & PRE:
                end = rng.choice(pools[i][MID]) if pools[i][MID] else word
            if flag & PG and rng.random() < p_start:
                start = donor(LS) or start
            if flag & PRE and rng.random() < p_end:
                end = donor(LE) or end
            if flag & (PG | PRE):
                if flag & PG:
                    new.append((start, PG))
                if flag & PRE:
                    new.append((end, PRE))
                rest = flag & (LS | LE)
                if rest:
                    new.append((word, rest))
            else:
                new.append((word, flag))
        out.append(new)
    return out


def pour(pages, source, start):
    n, out = start, []
    width = lambda words: sum(len("".join(w)) for w in words) + len(words) - 1
    for _, _, lines in pages:
        poured = []
        for segments in lines:
            limit = width([w for s in segments for w in s])
            words = []
            while not words or width(words + [source[n % len(source)]]) <= limit:
                words.append(source[n % len(source)])
                n += 1
            cuts, before = [], []
            for seg in segments[:-1]:
                before += seg
                cut = next((i + 1 for i in range(len(words)) if width(words[:i + 1]) >= width(before)), len(words))
                cuts.append(cut)
            parts = [words[a:b] for a, b in zip([0] + cuts, cuts + [len(words)]) if words[a:b]]
            poured.append(parts)
        out.append(tag(poured))
    return out


def source_words(path):
    return [tuple(GLYPH.findall(w)) for line in path.read_text().splitlines()
            if not line.startswith("#") for w in line.split()]


def counts(tokens):
    return {"LS": sum(1 for w, f in tokens if f & LS and w[0] != "?"),
            "PG": sum(1 for w, f in tokens if f & PG and w[0] != "?"),
            "LE": sum(1 for w, f in tokens if f & LE and w[-1] != "?"),
            "PRE": sum(1 for w, f in tokens if f & PRE and w[-1] != "?"),
            "MID": sum(1 for w, f in tokens if f & MID)}


def run(edition, filename, braces):
    pages = load(filename, braces)
    tagged = [tag(lines) for _, _, lines in pages]
    sources = {"Naibbe": source_words(NAIBBE), "Timm": source_words(TIMM)}
    glyphs = sorted({g for seq in [w for t in tagged for w, _ in t] + [w for s in sources.values() for w in s]
                     for g in seq if g != "?"})
    index = {g: i for i, g in enumerate(glyphs)}
    k = len(index)
    stat = lambda total: measure(total, k)
    res = {"pages": len(pages), "counts": counts([t for p in tagged for t in p]), "rows": {}}

    def row(name, vecs, extra_sd=None, label_counts=None):
        point = stat(total_of(vecs))
        ci = bootstrap(vecs, stat, f"{edition} {name}")
        res["rows"][name] = {"point": point, "ci": ci, "sd": extra_sd, "counts": label_counts}

    controls = [("positive", 0, 0.5), ("negative", 0, 0), ("symmetric", 0.5, 0.5), ("asymmetric", 0.6, 0.1)]
    for foreign, suffix in ((False, ""), (True, " v1")):
        for name, a, b in controls:
            points = [stat(total_of([vectors(p, index) for p in
                                     plant(tagged, a, b, foreign, random.Random(f"{edition} {name} {s}"))]))
                      for s in range(SEEDS)]
            one = plant(tagged, a, b, foreign, random.Random(f"{edition} {name} report"))
            row(name + suffix, [vectors(p, index) for p in one], [sd(c) for c in zip(*points)])

    full = total_of([vectors(t, index) for t in tagged])
    c = [full[n * k:(n + 1) * k] for n in range(6)]
    le, mide = c[3], c[5]
    end_score = {g: math.log((le[i] + 0.5) / (sum(le) + 0.5 * k)) - math.log((mide[i] + 0.5) / (sum(mide) + 0.5 * k))
                 for g, i in index.items()}

    def d_pre(page_tokens):
        out = []
        for tokens in page_tokens:
            a = [end_score[w[-1]] for w, f in tokens if f & PRE and w[-1] != "?"]
            b = [end_score[w[-1]] for w, f in tokens if f & MID and w[-1] != "?"]
            out.append((sum(a), len(a), sum(b), len(b)))
        return out

    dstat = lambda t: (t[0] / t[1] - t[2] / t[3],)
    for name, source in sources.items():
        rng = random.Random(f"{edition} {name}")
        points = [dstat(total_of(d_pre(pour(pages, source, rng.randrange(len(source))))))[0] for _ in range(SEEDS)]
        vecs = d_pre(pour(pages, source, random.Random(f"{edition} {name} report").randrange(len(source))))
        res["rows"][name] = {"point": [dstat(total_of(vecs))[0]], "ci": bootstrap(vecs, dstat, f"{edition} {name}"),
                             "sd": [sd(points)]}

    groups = {"all": lambda v: True, "A": lambda v: v.get("L") == "A", "B": lambda v: v.get("L") == "B",
              "hand2 outside M": lambda v: v.get("H") == "2" and v.get("Q") != "M",
              "quire M": lambda v: v.get("Q") == "M", "hand1": lambda v: v.get("H") == "1"}
    for name, keep in groups.items():
        sel = [t for (_, v, _), t in zip(pages, tagged) if keep(v)]
        n = counts([t for p in sel for t in p])
        row("Voynich " + name, [vectors(t, index) for t in sel], None, n)
    return res


if __name__ == "__main__":
    braces = "delete" if sys.argv[2:] == ["--braces", "delete"] else "keep"
    result = {ed: run(ed, f, braces) for ed, f in EDITIONS}
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
