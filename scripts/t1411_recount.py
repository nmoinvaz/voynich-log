#!/usr/bin/env python3
"""Recount of the line-final -m tests on ZL3b."""

import collections
import json
import pathlib
import random
import re
import sys

SUFFIXES = ("aiiin", "aiin", "ain", "iin", "in")
DRAWS = 2000
SEED = 1411


def load(path, braces):
    pages = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if head:
            lang = re.search(r"\$L=(\w)", head[2])
            pages[head[1]] = (lang[1] if lang else None, [])
            continue
        locus = re.match(r"<(f\w+)\.\w+,.(\w)\w>\s+(.*)", raw)
        if not locus or locus[2] != "P":
            continue
        text = re.sub(r"<!.*?>", "", locus[3])
        text = re.sub(r"<[-~]>", ".", text)
        text = re.sub(r"<.*?>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        if braces == "delete":
            text = re.sub(r"\{.*?\}", "", text)
        text = text.replace("{", "").replace("}", "")
        text = re.sub(r"@\d+;", "?", text)
        words = [w for w in re.split(r"[.,\s]+", text) if re.fullmatch(r"[a-z]+", w)]
        if words:
            pages[locus[1]][1].append(words)
    return pages


def forms(word, vocab, suffixes):
    stem = word[:-1].rstrip("ai")
    return [stem + s for s in suffixes if stem + s in vocab]


def t090(pages, lang, suffixes):
    lines = [line for tongue, page in pages.values() if tongue == lang for line in page]
    mid = [w for line in lines for w in line[:-1]]
    vocab = set(mid)
    final_m = [line[-1] for line in lines if line[-1].endswith("m")]
    base = [w for w in mid if w[-1] in "lr"]
    hit_m = [w for w in final_m if forms(w, vocab, suffixes)]
    hit_b = sum(bool(forms(w, vocab, suffixes)) for w in base)
    share = 100 * len(hit_m) / len(final_m)
    baseline = 100 * hit_b / len(base)
    examples = sorted(collections.Counter(hit_m).items(), key=lambda kv: (-kv[1], kv[0]))[:6]
    return {
        "m_tokens": len(final_m),
        "m_hits": len(hit_m),
        "share": share,
        "base_tokens": len(base),
        "base_hits": hit_b,
        "baseline": baseline,
        "difference": share - baseline,
        "call": "short-form-like" if share >= 60 and share - baseline >= 15 else "refuted",
        "examples": [[w, n, sorted(forms(w, vocab, suffixes))] for w, n in examples],
    }


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def pearson(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / (sxx * syy) ** 0.5


def partial(x, y, z):
    xy, xz, yz = pearson(x, y), pearson(x, z), pearson(y, z)
    return (xy - xz * yz) / ((1 - xz * xz) * (1 - yz * yz)) ** 0.5


def t091(pages):
    rows = []
    for tongue, lines in pages.values():
        if tongue != "B" or len(lines) < 10:
            continue
        n = len(lines)
        rows.append((
            sum(line[-1].endswith("m") for line in lines) / n,
            sum(line[-1].endswith("in") for line in lines) / n,
            sum(map(len, lines)) / n,
        ))
    m, i, w = (ranks(list(col)) for col in zip(*rows))
    observed = partial(m, i, w)
    rng = random.Random(SEED)
    shuffled = list(m)
    low = 0
    for _ in range(DRAWS):
        rng.shuffle(shuffled)
        low += partial(shuffled, i, w) <= observed + 1e-12
    return {
        "pages": len(rows),
        "rho_m_in": pearson(m, i),
        "rho_m_words": pearson(m, w),
        "rho_in_words": pearson(i, w),
        "partial": observed,
        "low": low,
        "draws": DRAWS,
        "p": (low + 1) / (DRAWS + 1),
        "call": "trade-off" if observed <= -0.3 and (low + 1) / (DRAWS + 1) < 0.05 else "refuted",
    }


def main():
    source, out = map(pathlib.Path, sys.argv[1:3])
    result = {}
    for braces in ("keep", "delete"):
        pages = load(source, braces)
        result[braces] = {
            "t090": {lang: t090(pages, lang, SUFFIXES) for lang in "AB"},
            "t090_four_endings": {lang: t090(pages, lang, SUFFIXES[1:]) for lang in "AB"},
            "t091": t091(pages),
        }
    out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
