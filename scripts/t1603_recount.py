"""Blind recount of stream rho (T103)."""
import json, math, random, re, sys, unicodedata
from collections import Counter
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"


def latin_lines():
    xml = (DL / "bible/Latin.xml").read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"<seg\b[^>]*>(.*?)</seg>", xml, re.S):
        text = unicodedata.normalize("NFD", seg).lower().replace("æ", "ae").replace("œ", "oe")
        text = "".join(c for c in text if not unicodedata.combining(c))
        words += re.findall(r"[a-z]+", text)
        if len(words) >= 30000:
            break
    words = words[:30000]
    return [words[i:i + 8] for i in range(0, len(words), 8)]


def recut(lines, seed):
    rng = random.Random(seed)
    out = []
    for line in lines:
        s = "".join(line)
        cuts = sorted(rng.sample(range(1, len(s)), len(line) - 1))
        out.append([s[a:b] for a, b in zip([0] + cuts, cuts + [len(s)])])
    return out


ONSETS = {a + b for a in "pbtdcgf" for b in "lr"} | {"ch", "ph", "th", "qu"}


def syllables(word):
    nuclei = [m.span() for m in re.finditer(r"[aeiouy]+", word)]
    cuts = [0]
    for (_, end), (start, _) in zip(nuclei, nuclei[1:]):
        cluster = word[end:start]
        if len(cluster) <= 1:
            cuts.append(end)
        elif cluster[-2:] in ONSETS:
            cuts.append(start - 2)
        else:
            cuts.append(start - 1)
    cuts.append(len(word))
    return [word[a:b] for a, b in zip(cuts, cuts[1:])]


def blocks(line):
    s = "".join(line)
    return [s[i:i + 4] for i in range(0, len(s), 4)]


GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")


def voynich_lines(language):
    lines, current = [], None
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="latin-1").splitlines():
        page = re.match(r"<f[^.>]+>\s+<!(.*)>", raw)
        if page:
            found = re.search(r"\$L=(\w)", page.group(1))
            current = found.group(1) if found else None
            continue
        locus = re.match(r"<f[^>]*\.\d+,.(\w)\w*[^>]*>\s+(.*)", raw)
        if not locus or locus.group(1) != "P" or current != language:
            continue
        text = re.sub(r"<[^>]*>", "", locus.group(2))
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = text.replace("{", "").replace("}", "")
        words = [w.strip() for w in re.split(r"[.,]", text)]
        lines.append([None if "?" in w or "*" in w else GLYPH.findall(w) for w in words if w])
    return lines


def tables(lines):
    within, across = Counter(), Counter()
    for line in lines:
        for unit in line:
            if unit:
                within.update(zip(unit, unit[1:]))
        for left, right in zip(line, line[1:]):
            if left and right:
                across[left[-1], right[0]] += 1
    return within, across


def margins(table):
    rows, cols = Counter(), Counter()
    for (a, b), n in table.items():
        rows[a] += n
        cols[b] += n
    return rows, cols, sum(table.values())


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2
        i = j + 1
    return out


def pearson(x, y):
    mx, my = math.fsum(x) / len(x), math.fsum(y) / len(y)
    sxy = math.fsum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = math.fsum((a - mx) ** 2 for a in x)
    syy = math.fsum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


def stream_rho(lines, floor=20):
    within, across = tables(lines)
    wr, wc, wn = margins(within)
    ar, ac, an = margins(across)
    x, y = [], []
    for a in sorted(set(wr) & set(ar)):
        for b in sorted(set(wc) & set(ac)):
            we, ae = wr[a] * wc[b] / wn, ar[a] * ac[b] / an
            if we >= floor and ae >= floor:
                x.append(across[a, b] / ae)
                y.append(within[a, b] / we)
    return pearson(ranks(x), ranks(y)), len(x)


def mi(table):
    rows, cols, total = margins(table)
    return math.fsum(n / total * math.log2(n * total / (rows[a] * cols[b]))
                     for (a, b), n in sorted(table.items()))


def r_value(lines, shuffles=100):
    within, _ = tables(lines)
    pairs = [(l[-1], r[0]) for line in lines for l, r in zip(line, line[1:]) if l and r]
    left, right = [a for a, _ in pairs], [b for _, b in pairs]
    rng = random.Random(0)
    null = []
    for _ in range(shuffles):
        rng.shuffle(right)
        null.append(mi(Counter(zip(left, right))))
    observed = mi(Counter(pairs))
    return (observed - math.fsum(null) / len(null)) / mi(within)


def mean_sd(values):
    mean = math.fsum(values) / len(values)
    return mean, math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (len(values) - 1))


def size(lines):
    return {"lines": len(lines), "units": sum(len(line) for line in lines)}


def main(out):
    latin = latin_lines()
    texts = {
        "latin_words": latin,
        "latin_syllables": [[s for w in line for s in syllables(w)] for line in latin],
        "latin_blocks": [blocks(line) for line in latin],
        "voynich_a": voynich_lines("A"),
        "voynich_b": voynich_lines("B"),
    }
    result = {}
    for name, lines in texts.items():
        rho, cells = stream_rho(lines)
        result[name] = {"rho": rho, "cells": cells, **size(lines)}
    for name in ("voynich_a", "voynich_b"):
        result[name]["R"] = r_value(texts[name])
    draws = []
    for seed in range(40):
        lines = recut(latin, seed)
        rho, cells = stream_rho(lines)
        draws.append((rho, cells, r_value(lines, 20)))
    result["latin_recut"] = {
        key: dict(zip(("mean", "sd"), mean_sd([d[i] for d in draws])))
        for i, key in enumerate(("rho", "cells", "R"))
    }
    Path(out).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


main(sys.argv[1])
