"""Independent recount of T686 under the reviewed code's conventions. See results/t1275/plan.md.
Usage: t1275_recount.py OUTDIR"""
import collections, csv, hashlib, json, math, random, re, sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEN = Path.home() / "Source/voynich-research/voynich_phase6/data/timm_generated_text.txt"
IVT = Path.home() / "Source/voynich-log/dl/ivtff"
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
BENCH = {"ckh": "k", "cth": "t", "cph": "p", "cfh": "f"}
CLASSES = "q ch sh o d y s t k p f".split()
READINGS = ("ZL3b", "GC2a", "IT2a")


# ---------- texts ----------

def timm():
    lines = [l.split() for l in GEN.read_text().split("\n") if l.split() and not l.startswith("#")]
    firsts = [TOK.findall(l[0])[0] for l in lines]
    return lines, [firsts[i:i + 29] for i in range(0, len(firsts), 29)]


def rows(name):
    """(language, page, first glyph, paragraph start) of each paragraph line holding a plain word."""
    table = None
    if name == "GC2a":
        table = json.loads((ROOT / "results/t442/t442b_tables.json").read_text())["GC"]
    lang, out = {}, []
    for raw in (IVT / f"{name}-n.txt").read_text(encoding="utf-8").split("\n"):
        if table:
            m = re.match(r"(<f\d+[rv]\d?\.\d+,[@+*=~&/!]?[A-Z]\w?>\s*)(.*)", raw)
            if m:
                parts = []
                for p in re.split(r"(<[^>]*>|[.,])", m[2]):
                    if p and not p.startswith("<") and p not in ".,":
                        p = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", p)
                        p = re.sub(r"\{([^}]*)\}", r"\1", p)
                        p = "".join(table.get(u, "?") for u in re.findall(r"@\d{3};|.", p) if not u.isspace())
                    parts.append(p)
                raw = m[1] + "".join(parts)
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start = "<%>" in t or m[3] == "@"
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        words = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if words and m[1] in lang:
            out.append((lang[m[1]], m[1], TOK.findall(words[0])[0], start))
    return out


def paragraphs(lines, language):
    out, page = [], None
    for lg, pg, first, start in lines:
        if lg != language:
            continue
        if start or pg != page:
            out.append([])
            page = pg
        out[-1].append(first)
    return out


def by_page(lines, language):
    pages = {}
    for lg, pg, first, _ in lines:
        if lg == language:
            pages.setdefault(pg, []).append(first)
    return list(pages.values())


def code(paras, names):
    short = {n: n for n in names}
    return [tuple(short.get(BENCH.get(g, g), "other") for g in p) for p in paras]


def commonest(paras):
    c = collections.Counter(BENCH.get(g, g) for p in paras for g in p)
    return sorted(c, key=lambda g: (-c[g], g))[:11]


# ---------- exact null: lines 1, 2 and last of a paragraph fixed, the others shuffled ----------

def blind(paras):
    return [p[:2] + tuple(sorted(p[2:-1])) + p[-1:] if len(p) > 4 else p for p in paras]


def mapped(p, a, b):
    return tuple(1 if g == a else 2 if g == b else 0 for g in p)


@lru_cache(None)
def suffix(prev, left, end):
    """{number of 1>2 edges: orderings} for the symbols still to place (counts of 0, 1, 2)."""
    if not any(left):
        return {int(prev == 1 and end == 2): 1}
    out = collections.Counter()
    for s in range(3):
        if left[s]:
            rest = left[:s] + (left[s] - 1,) + left[s + 1:]
            add = int(prev == 1 and s == 2)
            for k, n in suffix(s, rest, end).items():
                out[k + add] += n * left[s]
    return dict(out)


def paragraph(q):
    if len(q) < 5:
        return {sum(x == 1 and y == 2 for x, y in zip(q, q[1:])): 1}
    add = int(q[0] == 1 and q[1] == 2)
    mid = q[2:-1]
    return {k + add: n for k, n in suffix(q[1], (mid.count(0), mid.count(1), mid.count(2)), q[-1]).items()}


def convolve(a, b):
    out = collections.defaultdict(int)
    for i, x in a.items():
        for j, y in b.items():
            out[i + j] += x * y
    return out


def reference(paras, pair):
    """Tails and two-sided p of every reachable count."""
    total = {0: 1}
    for p in paras:
        if pair[0] in p and pair[1] in p:
            total = convolve(total, paragraph(mapped(p, *pair)))
    n, below, out = sum(total.values()), 0, {}
    for k in sorted(total):
        up = (n - below) / n
        below += total[k]
        low = below / n
        out[k] = (up, low, min(1.0, 2 * min(up, low)))
    mean = sum(k * v for k, v in total.items()) / n
    return out, mean


def bh(ps):
    order = sorted(range(len(ps)), key=ps.__getitem__)
    out, best = [0.0] * len(ps), 1.0
    for r in range(len(ps), 0, -1):
        i = order[r - 1]
        best = min(best, ps[i] * len(ps) / r)
        out[i] = best
    return out


def edges(paras):
    return collections.Counter(e for p in paras for e in zip(p, p[1:]))


def eligible(paras, syms):
    refs, means = {}, {}
    for a in syms:
        for b in syms:
            if a == b:
                continue
            ref, mean = reference(paras, (a, b))
            if mean >= 5 - 1e-9:
                refs[a, b], means[a, b] = ref, mean
    return refs, means


def call(obs, refs):
    q = dict(zip(refs, bh([refs[k][obs[k]][2] for k in refs])))
    return {k for k, v in q.items() if v <= .05}, q


def score(paras, pairs):
    bp = blind(paras)
    refs, means = {}, {}
    for k in pairs:
        refs[k], means[k] = reference(bp, k)
    obs = edges(paras)
    hits, q = call(obs, refs)
    out = []
    for k in pairs:
        up, low, p = refs[k][obs[k]]
        sign = (obs[k] > means[k]) - (obs[k] < means[k]) if k in hits else 0
        hidden = sign < 0 and any((k[0] == h[0] or k[1] == h[1]) and obs[h] > means[h]
                                  and refs[h][obs[h]][2] < p for h in hits)
        out.append(dict(a=k[0], b=k[1], O=obs[k], E=means[k], up=up, low=low, p=p, q=q[k],
                        sign=sign, hidden=hidden))
    return out


def summary(table):
    return dict(eligible=len(table), excess=sum(r["sign"] > 0 for r in table),
                short=sum(r["sign"] < 0 and not r["hidden"] for r in table),
                displaced=sum(r["hidden"] for r in table),
                excess_pairs=[f"{r['a']}>{r['b']} {r['O']}/{r['E']:.1f}" for r in table if r["sign"] > 0])


# ---------- power gate ----------

def shuffled(paras, rng):
    out = []
    for p in paras:
        if len(p) >= 5:
            mid = list(p[2:-1])
            rng.shuffle(mid)
            p = p[:2] + tuple(mid) + p[-1:]
        out.append(p)
    return out


def sampler(paras, pair, goal):
    """Draws of the whole text, uniform over shuffles that hold exactly goal edges of the pair."""
    idx = [i for i, p in enumerate(paras) if pair[0] in p and pair[1] in p]
    dists = [paragraph(mapped(paras[i], *pair)) for i in idx]
    fixed = sum(next(iter(d)) for d in dists if len(d) == 1)
    free = [(i, d) for i, d in zip(idx, dists) if len(d) > 1]
    tail = [{0: 1}]
    for _, d in reversed(free):
        tail.append(convolve(d, tail[-1]))
    tail.reverse()

    def pick(options, rng):
        t = rng.randrange(sum(w for _, w in options))
        for value, w in options:
            if t < w:
                return value
            t -= w

    def draw(rng):
        text = shuffled(paras, rng)
        need = goal - fixed
        for n, (i, d) in enumerate(free):
            here = pick([(k, w * tail[n + 1].get(need - k, 0)) for k, w in d.items()], rng)
            need -= here
            q = mapped(paras[i], *pair)
            mid = q[2:-1]
            left = (mid.count(0), mid.count(1), mid.count(2))
            prev, end, want = q[1], q[-1], here - int(q[0] == 1 and q[1] == 2)
            seq = []
            while any(left):
                opts = []
                for s in range(3):
                    if left[s]:
                        rest = left[:s] + (left[s] - 1,) + left[s + 1:]
                        got = int(prev == 1 and s == 2)
                        opts.append(((s, rest, got), left[s] * suffix(s, rest, end).get(want - got, 0)))
                prev, left, got = pick(opts, rng)
                want -= got
                seq.append(prev)
            others = [g for g in paras[i][2:-1] if g not in pair]
            rng.shuffle(others)
            others = iter(others)
            text[i] = paras[i][:2] + tuple(pair[0] if s == 1 else pair[1] if s == 2 else next(others)
                                           for s in seq) + paras[i][-1:]
        assert need == 0
        return text

    return draw


def gate(paras, syms, draws=200):
    bp = blind(paras)
    refs, means = eligible(bp, syms)
    rates, goals = {}, {}
    for n, k in enumerate(refs):
        goal = goals[k] = int(1.7 * means[k] + .5)
        rates[k] = 0.0
        if goal in refs[k]:
            draw, rng = sampler(bp, k, goal), random.Random(127500 + n)
            found = 0
            for _ in range(draws):
                text = draw(rng)
                obs = edges(text)
                assert obs[k] == goal
                found += k in call(obs, refs)[0] and goal > means[k]
            rates[k] = found / draws
    big = {k: sum(math.comb(20, i) * r ** i * (1 - r) ** (20 - i) for i in range(16, 21))
           for k, r in rates.items()}
    rng = random.Random(1275)
    clean = sum(not call(edges(shuffled(bp, rng)), refs)[0] for _ in range(20))
    return refs, dict(eligible=len(refs), powered=sum(r >= .8 for r in rates.values()),
                      powered_expected=sum(big.values()),
                      powered_se=math.sqrt(sum(v * (1 - v) for v in big.values())), clean=clean,
                      rates={f"{a}>{b}": r for (a, b), r in rates.items()})


# ---------- beside measures: raw first glyph, all lines of a page ----------

def same_opening(pages):
    seen, expected, n = 0, 0.0, 0
    for p in pages:
        if len(p) > 1:
            seen += sum(a == b for a, b in zip(p, p[1:]))
            expected += sum(c * (c - 1) for c in collections.Counter(p).values()) / len(p)
            n += len(p) - 1
    return dict(pairs=n, oe=seen / expected)


def mi(pages):
    c = collections.Counter(e for p in pages for e in zip(p, p[1:]))
    n = sum(c.values())
    left, right = collections.Counter(), collections.Counter()
    for (a, b), v in c.items():
        left[a] += v
        right[b] += v
    return sum(v / n * math.log2(v * n / (left[a] * right[b])) for (a, b), v in c.items())


def z_score(pages, seed, draws=2000):
    rng = random.Random(seed)
    work = [list(p) for p in pages]
    null = []
    for _ in range(draws):
        for p in work:
            rng.shuffle(p)
        null.append(mi(work))
    m = sum(null) / draws
    return (mi(pages) - m) / math.sqrt(sum((x - m) ** 2 for x in null) / draws)


def opening_mi(pages):
    others = [z_score(pages, s) for s in range(1001, 1021)]
    m = sum(others) / len(others)
    return dict(mi=mi(pages), z=z_score(pages, 586),
                z_se=math.sqrt(sum((x - m) ** 2 for x in others) / (len(others) - 1)))


def main(out):
    result = dict(gen_sha256=hashlib.sha256(GEN.read_bytes()).hexdigest())

    lines, pages = timm()
    words = [w for l in lines for w in l]
    names = commonest(pages)
    paras = code(pages, names)
    refs, g = gate(paras, names + ["other"])
    table = score(paras, list(refs))
    result["seed19"] = dict(
        lines=len(lines), words=len(words), types=len(set(words)),
        word_length=sum(map(len, words)) / len(words),
        line_length=sum(len(" ".join(l)) for l in lines) / len(lines),
        paragraphs=len(paras), classes=names, gate=g, score=summary(table), rows=table,
        same=same_opening(pages), miz=opening_mi(pages))

    text = {n: rows(n) for n in READINGS}
    zl_pairs = None
    for name in READINGS:
        raw = paragraphs(text[name], "A") + paragraphs(text[name], "B")
        paras = code(raw, CLASSES)
        entry = result[name] = dict(paragraphs=len(paras), lines=sum(map(len, paras)))
        if name == "ZL3b":
            refs, entry["gate"] = gate(paras, CLASSES + ["other"])
            zl_pairs = list(refs)
        table = score(paras, zl_pairs)
        entry.update(score=summary(table), rows=table)
    for lang in "AB":
        pages = by_page(text["ZL3b"], lang)
        result["Voynich " + lang] = dict(same=same_opening(pages), miz=opening_mi(pages),
                                        same_bench_merged=same_opening(code(pages, CLASSES))["oe"])
    result["seed19"]["same_bench_merged"] = same_opening(code(timm()[1], result["seed19"]["classes"]))["oe"]
    (out / "counts.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    main(out)
