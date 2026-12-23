"""Independent recount of T342 (T1421), written to results/t1421/plan.md."""

import hashlib
import random
import re
import sys
from collections import Counter
from math import exp, pi, sqrt
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
PAGE = re.compile(r"<(f[^.,>]+)>\s*<!(.*)>")
LOCUS = re.compile(r"<f[^.,>]+\.[^,>]*,.(.)[^>]*>\s*(.*)$")
RESAMPLES = 2000
SEED = 1421


def clean(text):
    text = re.sub(r"<[-~]>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*)(?::[^\]]*)?\]", r"\1", text)
    return text.replace("{", "").replace("}", "").replace("'", "")


def paragraphs():
    """Yield (language, [word as a tuple of glyphs]) for each A or B paragraph."""
    lang = None
    words = []
    for line in DATA.read_text(encoding="latin-1").splitlines():
        if line.startswith("#"):
            continue
        page = PAGE.match(line)
        if page:
            if words:
                yield lang, words
                words = []
            found = re.search(r"\$L=([AB])", page[2])
            lang = found[1] if found else None
            continue
        locus = LOCUS.match(line)
        if not locus or lang is None or locus[1] != "P":
            continue
        raw = locus[2]
        if "<%>" in raw and words:
            yield lang, words
            words = []
        words += [tuple(GLYPH.findall(w)) for w in re.split(r"[.,\s]+", clean(raw))
                  if w and "?" not in w]
        if "<$>" in raw and words:
            yield lang, words
            words = []
    if words:
        yield lang, words


def one_edit(a, b):
    """Index of the single edit in the longer word, or None if the distance is not 1."""
    if len(a) < len(b):
        a, b = b, a
    if len(a) - len(b) > 1 or a == b:
        return None
    i = 0
    while i < len(b) and a[i] == b[i]:
        i += 1
    rest = i + 1
    if a[rest:] != b[rest if len(a) == len(b) else i:]:
        return None
    return i


def position(a, b, i):
    if i == 0:
        return "first"
    return "last" if i == max(len(a), len(b)) - 1 else "inside"


def local_pairs(paras):
    found = []
    for words in paras:
        for k, word in enumerate(words):
            if len(word) < 2:
                continue
            for prev in reversed(words[max(0, k - 3):k]):
                i = one_edit(word, prev) if len(prev) >= 2 else None
                if i is not None:
                    found.append(position(word, prev, i))
                    break
    return found


def background(paras):
    counts = Counter(w for words in paras for w in words if len(w) >= 2)
    pairs = set()
    frames = {}
    for word in counts:
        for i in range(len(word)):
            short = word[:i] + word[i + 1:]
            if short in counts:
                pairs.add((short, word))
            frames.setdefault((len(word), i, short), []).append(word)
    for group in frames.values():
        for x, u in enumerate(group):
            for v in group[x + 1:]:
                pairs.add((u, v) if u < v else (v, u))
    total = end = 0
    for u, v in sorted(pairs):
        weight = counts[u] * counts[v]
        total += weight
        end += weight * (position(u, v, one_edit(u, v)) != "inside")
    return 100 * end / total, len(counts), len(pairs), end, total


def bootstrap(flags, bg):
    rng = random.Random(SEED)
    n = len(flags)
    diffs = sorted(100 * sum(rng.choices(flags, k=n)) / n - bg for _ in range(RESAMPLES))
    mean = sum(diffs) / RESAMPLES
    sd = sqrt(sum((d - mean) ** 2 for d in diffs) / (RESAMPLES - 1))
    density = exp(-1.959964 ** 2 / 2) / sqrt(2 * pi)
    se = sd * sqrt(0.025 * 0.975 / RESAMPLES) / density
    return diffs[50], diffs[1949], se


def main():
    print("data_sha256", hashlib.sha256(DATA.read_bytes()).hexdigest())
    paras = list(paragraphs())
    by_lang = {lang: [w for l, w in paras if l == lang] for lang in "AB"}
    by_lang["A+B"] = by_lang["A"] + by_lang["B"]
    local = {lang: local_pairs(by_lang[lang]) for lang in "AB"}
    local["A+B"] = local["A"] + local["B"]
    for lang, texts in by_lang.items():
        where = Counter(local[lang])
        n = len(local[lang])
        flags = [int(p != "inside") for p in local[lang]]
        bg, types, npairs, end, total = background(texts)
        diff = 100 * sum(flags) / n - bg
        low, high, se = bootstrap(flags, bg)
        print(lang, "paragraphs", len(texts), "tokens", sum(map(len, texts)),
              "types2", types, "type_pairs", npairs)
        print(lang, "count", n, "first_n", where["first"], "last_n", where["last"],
              "inside_n", where["inside"])
        print(lang, f"first {100 * where['first'] / n:.4f}", f"last {100 * where['last'] / n:.4f}",
              f"background {bg:.4f}", f"bg_end {end}", f"bg_total {total}")
        print(lang, f"diff {diff:+.4f}", f"low {low:+.4f}", f"high {high:+.4f}", f"se_end {se:.4f}")


if __name__ == "__main__":
    sys.exit(main())
