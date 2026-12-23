"""T1592: independent recount of T378, as results/t1592/plan.md states it.

Usage: t1592_count.py DL OUTDIR
"""

import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

VGLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|.")
MINF, MINPAIRS, SEEDS = 5, 10, 20


def clean(text):
    text = re.sub(r"<!.*?>|<%>|<\$>", "", text)
    text = re.sub(r"<[-~]>", ".", text)
    text = re.sub(r"<.*?>", "", text)
    text = re.sub(r"@\d+;", "?", text)
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}']", "", text)
    words = (w.lower() for w in re.split(r"[.,\s]+", text))
    return [w for w in words if re.fullmatch("[a-z]+", w)]


def voynich_lines(path):
    """(page, language, words) per paragraph line."""
    lines, lang = [], {}
    for raw in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        head = re.match(r"<(f\w+)>", raw)
        if head:
            got = re.search(r"\$L=([AB])", raw)
            lang[head[1]] = got[1] if got else None
            continue
        locus = re.match(r"<(f\w+)\.\d+\w*,.P\w?[^>]*>\s*(.*)", raw)
        if locus:
            words = clean(locus[2])
            if words:
                lines.append((locus[1], lang.get(locus[1]), words))
    return lines


def latin_words(path):
    words = []
    for seg in ET.parse(path).getroot().iter():
        if seg.tag.split("}")[-1] == "seg":
            words += re.findall("[a-z]+", "".join(seg.itertext()).lower())
    return words[:60000]


def pour(lines, words):
    out, at = [], 0
    for page, lang, line in lines:
        out.append((page, lang, words[at:at + len(line)]))
        at += len(line)
    assert at <= len(words)
    return out


def plant(lines, seed):
    rng = random.Random(seed)
    return [(page, lang, ["".join("V" if c == "u" and rng.random() < 0.5 else c for c in w)
                          for w in line]) for page, lang, line in lines]


def cosine(a, b):
    if not a or not b:
        return 0.0
    if len(a) > len(b):
        a, b = b, a
    dot = sum(n * b.get(k, 0) for k, n in a.items())
    return dot / math.sqrt(sum(n * n for n in a.values()) * sum(n * n for n in b.values()))


def analyze(lines, split):
    """Total minimal pairs, and per glyph pair (pairs, mean residual, z, first, inside, last)."""
    count, vec = Counter(), defaultdict(lambda: (Counter(), Counter(), Counter()))
    for page, _, words in lines:
        for i, w in enumerate(words):
            count[w] += 1
            if i:
                vec[w][0][words[i - 1]] += 1
            if i + 1 < len(words):
                vec[w][1][words[i + 1]] += 1
            vec[w][2][page] += 1

    groups = defaultdict(list)
    for w in sorted(count):
        if count[w] < MINF:
            continue
        g = tuple(split(w))
        for i in range(len(g)):
            groups[len(g), i, g[:i] + g[i + 1:]].append((g[i], w))

    pairs = []
    for (length, i, _), members in sorted(groups.items()):
        where = 0 if i == 0 else 2 if i == length - 1 else 1
        for x, (ga, a) in enumerate(members):
            for gb, b in members[x + 1:]:
                sim = sum(cosine(vec[a][s], vec[b][s]) for s in range(3)) / 3
                lo, hi = sorted((count[a], count[b]))
                pairs.append((tuple(sorted((ga, gb))), where, (lo.bit_length(), hi.bit_length()), sim))

    bins = defaultdict(list)
    for *_, key, sim in pairs:
        bins[key].append(sim)
    mean = {key: math.fsum(v) / len(v) for key, v in bins.items()}
    res = [sim - mean[key] for *_, key, sim in pairs]
    avg = math.fsum(res) / len(res)
    sd = math.sqrt(math.fsum((r - avg) ** 2 for r in res) / len(res))

    by = defaultdict(list)
    for (glyphs, where, _, _), r in zip(pairs, res):
        by[glyphs].append((r, where))
    rows = {}
    for glyphs, got in by.items():
        k = len(got)
        if k >= MINPAIRS:
            m = math.fsum(r for r, _ in got) / k
            at = Counter(w for _, w in got)
            rows["/".join(glyphs)] = (k, m, m / (sd / math.sqrt(k)), at[0], at[1], at[2])
    return len(pairs), rows


def emit(out, text, seed, result):
    total, rows = result
    out.append(f"{text},{seed},*,{total},,,,,")
    for pair, (k, m, z, first, inside, last) in sorted(rows.items(), key=lambda r: (-r[1][2], r[0])):
        out.append(f"{text},{seed},{pair},{k},{m:.6f},{z:.4f},{first},{inside},{last}")


def main(dl, outdir):
    dl, outdir = Path(dl), Path(outdir)
    bible = latin_words(dl / "bible" / "Latin.xml")
    for name in ("ZL3b-n", "IT2a-n"):
        lines = voynich_lines(dl / "ivtff" / f"{name}.txt")
        latin = pour(lines, bible)
        out = ["text,seed,pair,pairs,residual,z,first,inside,last"]
        emit(out, "latin", "", analyze(latin, list))
        for seed in range(SEEDS):
            emit(out, "planted", seed, analyze(plant(latin, seed), list))
        for text, langs in (("A+B", "AB"), ("A", "A"), ("B", "B")):
            part = [x for x in lines if x[1] and x[1] in langs]
            emit(out, text, "", analyze(part, VGLYPH.findall))
        (outdir / f"counts_{name}.csv").write_text("\n".join(out) + "\n")
        print(name, "paragraph lines", len(lines), "words", sum(len(x[2]) for x in lines))


main(*sys.argv[1:])
