"""T1122: T977's B paragraph score, rebuilt from its plan. Usage: DATADIR OUTDIR [--set k=v] [--draws N]"""
import argparse, ctypes, json, math, os, random, re
from collections import Counter
from fractions import Fraction

FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
DEFAULTS = dict(pages="all", para="mark+first", comma="split", gap="split", apos="drop",
                braces="keep", code="glyph", alt="first", unreadable="q", short="remove",
                null="perm", draws="1000", seed="t1122")
BLIND = dict(pages="rv", apos="keep", unreadable="drop")

PAGE = re.compile(r"^<(f[^.>]+)>\s*(<!.*>)?")
LOCUS = re.compile(r"^<(f[^.>]+)\.(\w+),(.)(\w)\w*(;\w)?>\s*(.*)$")


def words_of(text, o):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<->|<~>", "." if o["gap"] == "split" else "", text)
    text = re.sub(r"<[^>]*>", "", text)
    pick = 1 if o["alt"] == "first" else 2
    text = re.sub(r"\[([^\]:]*):([^\]:]*)[^\]]*\]", lambda m: m.group(pick), text)
    if o["braces"] == "keep":
        text = text.replace("{", "").replace("}", "")
    else:
        text = re.sub(r"\{[^}]*\}", "?", text)
    text = re.sub(r"@(\d+);", (lambda m: chr(0xE000 + int(m.group(1)))) if o["code"] == "glyph" else "?", text)
    if o["apos"] == "drop":
        text = text.replace("'", "")
    if o["comma"] == "join":
        text = text.replace(",", "")
    words = [w for w in re.split(r"[.,\s]+", text) if w]
    bad = {"drop": "?*", "q": "?", "keep": ""}[o["unreadable"]]
    words = [w for w in words if not any(c in w for c in bad)]
    return words


def read(path, o):
    """Pages in file order as (page, [paragraph]), a paragraph being [first line number, words]."""
    pages, order, lang = {}, [], {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for num, line in enumerate(fh, 1):
            line = line.rstrip("\r\n")
            if line.startswith("#"):
                continue
            m = LOCUS.match(line)
            if not m:
                m = PAGE.match(line)
                if m:
                    tag = re.search(r"\$L=(\w)", m.group(2) or "")
                    lang[m.group(1)] = tag.group(1) if tag else ""
                continue
            page, kind, text = m.group(1), m.group(4), m.group(6)
            if kind != "P" or lang.get(page) != "B":
                continue
            if o["pages"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", page):
                continue
            if page not in pages:
                pages[page] = []
                order.append(page)
            paras = pages[page]
            mark = "<%>" in re.sub(r"<![^>]*>", "", text)
            after_end = o["para"] == "end" and paras and paras[-1][2]
            if not paras or (mark and o["para"] != "end") or after_end:
                paras.append([num, [], False])
            paras[-1][1].extend(words_of(text, o))
            paras[-1][2] = "<$>" in text
    return [(p, [(q[0], q[1]) for q in pages[p]]) for p in order]


def layout(raw, o):
    """Kept pages as (page, stream, sizes, first line numbers)."""
    out = []
    for page, paras in raw:
        long = [(n, w) for n, w in paras if len(w) >= 10]
        if len(long) < 2:
            continue
        used = long if o["short"] == "remove" else [(n, w) for n, w in paras if w]
        out.append((page, [x for _, w in used for x in w], [len(w) for _, w in used], [n for n, _ in used]))
    return out


def same(words):
    return sum(c * (c - 1) // 2 for c in Counter(words).values())


def weigher(stream):
    cache = {}

    def w(start, size):
        v = cache.get((start, size))
        if v is None:
            v = cache[(start, size)] = same(stream[start:start + size])
        return v
    return w


def cut(w, sizes):
    start = total = 0
    for z in sizes:
        total += w(start, z)
        start += z
    return total


def turn(stream, sizes, k):
    """T910's null, used as a negative control: rotate the words and keep the sizes in order."""
    return cut(weigher(stream[k:] + stream[:k]), sizes)


def exact_moments(w, sizes):
    """Mean and variance of the same-type pairs over all orders of the sizes, by the set of paragraphs placed."""
    k = len(sizes)
    start, first, second = [0] * (1 << k), [0] * (1 << k), [0] * (1 << k)
    orders = [math.factorial(bin(m).count("1")) for m in range(1 << k)]
    for mask in range(1 << k):
        at, s1, s2, n = start[mask], first[mask], second[mask], orders[mask]
        for i, z in enumerate(sizes):
            if not mask >> i & 1:
                to, v = mask | 1 << i, w(at, z)
                start[to] = at + z
                first[to] += s1 + n * v
                second[to] += s2 + 2 * v * s1 + n * v * v
    mean = Fraction(first[-1], orders[-1])
    return mean, Fraction(second[-1], orders[-1]) - mean * mean


def exact(pages):
    num = mean = var = den = 0
    for _, stream, sizes, _ in pages:
        w = weigher(stream)
        m, v = exact_moments(w, sizes)
        num, mean, var = num + cut(w, sizes), mean + m, var + v
        den += sum(z * (z - 1) // 2 for z in sizes)
    c, m, sd = num / den, float(mean) / den, math.sqrt(var) / den
    return dict(exact_mean=m, exact_sd=sd, exact_excess=(c - m) / m, exact_upper=(c + 1.645 * sd - m) / m)


def score(pages, reading, o):
    weigh = [weigher(s) for _, s, _, _ in pages]
    obs = [cut(w, z) for w, (_, _, z, _) in zip(weigh, pages)]
    num = sum(obs)
    den = sum(n * (n - 1) // 2 for p in pages for n in p[2])
    rng = random.Random(f"{o['seed']}:{reading}:B:real")
    draws = []
    for _ in range(int(o["draws"])):
        total = 0
        for w, (_, stream, sizes, _) in zip(weigh, pages):
            if o["null"] == "perm":
                z = sizes[:]
                rng.shuffle(z)
                total += cut(w, z)
            else:
                total += turn(stream, sizes, rng.randrange(1, len(stream)))
        draws.append(total)
    n = len(draws)
    mean = sum(draws) / n / den
    sd = math.sqrt(sum((d / den - mean) ** 2 for d in draws) / (n - 1))
    c = num / den
    hits = sum(d >= num for d in draws)
    return dict(
        pages=len(pages), paragraphs=sum(len(p[2]) for p in pages), words=sum(len(p[1]) for p in pages),
        two_paragraph_pages=sum(len(p[2]) == 2 for p in pages),
        num=num, den=den, C=c, mean=mean, sd=sd, excess=(c - mean) / mean,
        upper=(c + 1.645 * sd - mean) / mean, hits=hits, p=(1 + hits) / (n + 1),
    ), obs


def below_normal():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        if not k.SetPriorityClass(k.GetCurrentProcess(), 0x4000):
            raise OSError("priority not set")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("out")
    ap.add_argument("--set", action="append", default=[])
    args = ap.parse_args()
    o = dict(DEFAULTS, **dict(s.split("=", 1) for s in args.set))
    assert set(o) == set(DEFAULTS), "unknown setting"
    below_normal()
    os.makedirs(args.out, exist_ok=True)
    result, rows = {}, ["reading,page,paragraph,line,words,same_pairs"]
    for reading, name in FILES.items():
        pages = layout(read(os.path.join(args.data, name), o), o)
        assert pages, "no pages read"
        result[reading], _ = score(pages, reading, o)
        result[reading].update(exact(pages))
        for page, stream, sizes, lines in pages:
            start = 0
            for i, (z, line) in enumerate(zip(sizes, lines), 1):
                rows.append(f"{reading},{page},{i},{name}:{line},{z},{same(stream[start:start + z])}")
                start += z
    with open(os.path.join(args.out, "counts.json"), "w", newline="\n") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")
    with open(os.path.join(args.out, "paragraphs.csv"), "w", newline="\n") as fh:
        fh.write("\n".join(rows) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
