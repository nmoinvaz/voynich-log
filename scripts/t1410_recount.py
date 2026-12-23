import math
import re
import sys
from collections import Counter
from pathlib import Path

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Source/voynich-log/dl/ivtff"
PAGE = re.compile(r"<(f\w+)>\s*(?:<!(.*)>)?")
LOCUS = re.compile(r"<(f\w+)\.[^,>]+,[^>]+>\s*(.*)")


def clean(text, braces):
    text = text.replace("<->", " ").replace("<~>", " ")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"\{([^}]*)\}", r"\1" if braces == "keep" else "", text)
    text = re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m.group(1))), text)
    return [w for w in re.split(r"[.,\s]+", text) if w and "?" not in w]


def streams(braces):
    out, lang = {"A": [], "B": []}, None
    for line in (DATA / "ZL3b-n.txt").read_text(encoding="utf-8", errors="strict").splitlines():
        if line.startswith("#"):
            continue
        locus = LOCUS.match(line)
        if locus:
            if lang in out:
                out[lang] += clean(locus.group(2), braces)
            continue
        page = PAGE.match(line)
        if page:
            found = re.search(r"\$L=(\w)", page.group(2) or "")
            lang = found.group(1) if found else None
    return out


def slope(points):
    xs, ys = zip(*points)
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in points) / sum((x - mx) ** 2 for x in xs)


def zipf(tokens):
    freqs = sorted(Counter(tokens[:10000]).values(), reverse=True)
    return slope([(math.log(r), math.log(freqs[r - 1])) for r in range(10, min(1000, len(freqs)) + 1)]), len(freqs)


def heaps(tokens):
    ns = range(1000, min(20000, len(tokens)) + 1, 1000)
    return slope([(math.log(n), math.log(len(set(tokens[:n])))) for n in ns])


for braces in ("keep", "delete"):
    for lang, tokens in streams(braces).items():
        z, types = zipf(tokens)
        h = heaps(tokens)
        print(f"braces={braces} lang={lang} tokens={len(tokens)} types_10k={types} zipf={z:.6f} heaps={h:.6f}")
