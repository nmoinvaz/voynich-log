import math
import random
import re
import sys
from pathlib import Path

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def load(path, delete_braces):
    pages, hand, lang = [], None, None
    for raw in Path(path).read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f[^.>]+)>\s*(<!.*>)?", raw)
        if head:
            h = re.search(r"\$H=(\S)", raw)
            l = re.search(r"\$L=(\S)", raw)
            hand, lang = h and h.group(1), l and l.group(1)
            continue
        m = re.match(r"<f[^.>]+\.[^,>]+,.(\w)[^>]*>\s*(.*)", raw)
        if not m or m.group(1) != "P" or "<$>" in m.group(2):
            continue
        text = re.sub(r"<->|<~>", ".", m.group(2))
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        if delete_braces:
            text = re.sub(r"\{[^}]*\}", "", text)
        text = re.sub(r"@\d+;", "?", text)
        words = [w for w in re.split(r"[.,\s]+", text) if w]
        if len(words) < 2:
            continue
        def size(word):
            if "?" in word or "*" in word:
                return None
            n = len(GLYPH.findall(re.sub(r"[^a-z]", "", word.lower())))
            return n or None
        sizes = [size(w) for w in words]
        final = sizes[-1]
        mid = [s for s in sizes[1:-1] if s is not None]
        pages.append((hand, lang, final, mid))
    return pages


def totals(lines):
    fn = sum(1 for f, _ in lines if f is not None)
    fs = sum(f for f, _ in lines if f is not None)
    mn = sum(len(m) for _, m in lines)
    ms = sum(sum(m) for _, m in lines)
    return fn, fs / fn, mn, ms / mn


def quantile(values, q):
    pos = q * (len(values) - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (pos - lo)


def bootstrap(lines, draws, seed):
    rng = random.Random(seed)
    rows = [(0 if f is None else 1, f or 0, len(m), sum(m)) for f, m in lines]
    out = []
    for _ in range(draws):
        fn = fs = mn = ms = 0
        for a, b, c, d in rng.choices(rows, k=len(rows)):
            fn += a
            fs += b
            mn += c
            ms += d
        out.append(1 - (fs / fn) / (ms / mn))
    mean = sum(out) / draws
    sd = math.sqrt(sum((x - mean) ** 2 for x in out) / (draws - 1))
    out.sort()
    return quantile(out, 0.025), quantile(out, 0.975), sd


def main():
    path = sys.argv[1]
    print("loader,group,lines,final_n,final_mean,mid_n,mid_mean,shortening,lo200,hi200,sd200,lo20000,hi20000")
    for name, delete in (("keep_braces", False), ("delete_braces", True)):
        data = load(path, delete)
        groups = (("hand2", 0, "2", 1520), ("hand3", 0, "3", 1521), ("langB", 1, "B", 1518))
        for label, column, key, seed in groups:
            lines = [(r[2], r[3]) for r in data if r[column] == key]
            fn, fm, mn, mm = totals(lines)
            lo, hi, sd = bootstrap(lines, 200, seed)
            blo, bhi, _ = bootstrap(lines, 20000, seed + 100)
            print(f"{name},{label},{len(lines)},{fn},{fm:.4f},{mn},{mm:.4f},{100 * (1 - fm / mm):.3f},"
                  f"{100 * lo:.3f},{100 * hi:.3f},{100 * sd:.3f},{100 * blo:.3f},{100 * bhi:.3f}")


main()
