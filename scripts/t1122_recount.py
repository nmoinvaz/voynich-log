"""T1122: T977's B paragraph score, rebuilt from its plan. Usage: DATADIR OUTDIR [--set k=v] [--draws N]"""
import argparse, ctypes, json, math, os, random, re
from collections import Counter
from fractions import Fraction

FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
DEFAULTS = dict(pages="rv", para="mark+first", comma="split", gap="split", apos="keep",
                braces="keep", code="glyph", alt="first", unreadable="drop", short="remove",
                draws="1000", seed="t1122")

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
    if o["unreadable"] == "drop":
        words = [w for w in words if "?" not in w and "*" not in w]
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


def exact_mean(w, sizes):
    """Mean same-type pairs over all orders of the sizes, by subsets of the paragraphs placed before each one."""
    k = len(sizes)
    total = 0
    for i, z in enumerate(sizes):
        ways = Counter({(0, 0): 1})
        for j, y in enumerate(sizes):
            if j != i:
                for (m, s), c in list(ways.items()):
                    ways[(m + 1, s + y)] += c
        total += sum(c * math.factorial(m) * math.factorial(k - 1 - m) * w(s, z) for (m, s), c in ways.items())
    return Fraction(total, math.factorial(k))


def score(pages, reading, o):
    weigh = [weigher(s) for _, s, _, _ in pages]
    obs = [cut(w, z) for w, (_, _, z, _) in zip(weigh, pages)]
    num = sum(obs)
    den = sum(n * (n - 1) // 2 for p in pages for n in p[2])
    rng = random.Random(f"{o['seed']}:{reading}:B:real")
    draws = []
    for _ in range(int(o["draws"])):
        total = 0
        for w, (_, _, sizes, _) in zip(weigh, pages):
            z = sizes[:]
            rng.shuffle(z)
            total += cut(w, z)
        draws.append(total)
    n = len(draws)
    mean = sum(draws) / n / den
    sd = math.sqrt(sum((d / den - mean) ** 2 for d in draws) / (n - 1))
    c = num / den
    hits = sum(d >= num for d in draws)
    emean = sum(exact_mean(w, p[2]) for w, p in zip(weigh, pages)) / den
    return dict(
        pages=len(pages), paragraphs=sum(len(p[2]) for p in pages), words=sum(len(p[1]) for p in pages),
        two_paragraph_pages=sum(len(p[2]) == 2 for p in pages),
        num=num, den=den, C=c, mean=mean, sd=sd, excess=(c - mean) / mean,
        upper=(c + 1.645 * sd - mean) / mean, hits=hits, p=(1 + hits) / (n + 1),
        exact_mean=float(emean), exact_excess=c / float(emean) - 1,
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
