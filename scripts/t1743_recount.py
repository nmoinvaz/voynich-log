"""Recount of the T230 distribution tables. Usage: t1743_recount.py [--code]"""
import math
import re
import sys
from collections import Counter
from pathlib import Path

HOME = Path.home()
ZL = HOME / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
NAIBBE = HOME / "Source/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt"
TIMM = HOME / "Source/voynich-log/dl/timm_gen/repo/executable/generate/generated_text.txt"
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")


def voynich(language, delete_braces=False):
    """Pages of one Currier language, each a list of lines of words."""
    pages, current = [], None
    for raw in ZL.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f[^.>]+)>\s*(<!.*>)?", raw)
        if head:
            current = None
            if f"$L={language}" in raw:
                current = []
                pages.append(current)
            continue
        locus = re.match(r"<f[^.>]+\.\d+[^,>]*,[@+*=&~/!]P[^>]*>\s*(.*)", raw)
        if not locus or current is None:
            continue
        text = re.sub(r"<[^>]*>", "", locus.group(1))
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{[^}]*\}", "", text) if delete_braces else re.sub(r"[{}]", "", text)
        words = [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]
        if words:
            current.append(words)
    return [p for p in pages if p]


def stream(path):
    return [w for line in path.read_text(encoding="utf-8").splitlines()
            if not line.startswith("#") for w in line.split()]


def wrap(tokens, layout):
    out, at = [], 0
    for page in layout:
        size = sum(map(len, page))
        if at + size > len(tokens):
            break
        lines = []
        for line in page:
            lines.append(tokens[at:at + len(line)])
            at += len(line)
        out.append(lines)
    return out


def entropy(counts):
    total = sum(counts.values())
    return -sum(c / total * math.log2(c / total) for c in counts.values())


def traits(pages):
    words = [GLYPH.findall(w) for p in pages for line in p for w in line]
    words = [w for w in words if w]
    glyphs = Counter(g for w in words for g in w)
    total = sum(glyphs.values())
    pairs = Counter((a, b) for w in words for a, b in zip(w, w[1:]))
    first = Counter()
    for (a, _), c in pairs.items():
        first[a] += c
    lengths = [len(w) for w in words]
    mean = sum(lengths) / len(lengths)
    return {"tokens": len(words),
            "types": sum(c / total >= 0.001 for c in glyphs.values()),
            "h1": entropy(glyphs),
            "h2": entropy(pairs) - entropy(first),
            "mean": mean,
            "sd": math.sqrt(sum((n - mean) ** 2 for n in lengths) / len(lengths))}


def main():
    for delete in (False, True):
        for language in "AB":
            layout = voynich(language, delete)
            rows = {"Voynich": layout,
                    "Naibbe": wrap(stream(NAIBBE), layout),
                    "Timm": wrap(stream(TIMM), layout)}
            for name, pages in rows.items():
                values = traits(pages)
                print("braces_deleted" if delete else "braces_kept", language, name,
                      " ".join(f"{k}={v:.4f}" if isinstance(v, float) else f"{k}={v}"
                               for k, v in values.items()))


main()
