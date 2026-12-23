"""Blind recount of T178 and T181 from the report sections and task rows (results/t1383/plan.md).

usage: t1383_blind.py DL_DIR OUT_TSV
"""
import collections
import html
import math
import random
import re
import statistics
import sys
from pathlib import Path

LOCUS = re.compile(r"<(f\w+)\.\w+,.(\w)\w>\s+(.*)")
PAGE = re.compile(r"<(f\w+)>\s+<!(.*)>")
DRAWS = 200


def clean(text):
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"@\d+;", "", text)
    text = re.sub(r"[{}'?]", "", text)
    words = (re.sub(r"[^a-z]", "", w) for w in re.split(r"[.,]", text))
    return [w for w in words if w]


def voynich(path):
    paragraphs, current, language = [], None, {}
    page = None
    for line in path.read_text(encoding="utf-8").split("\n"):
        if m := PAGE.match(line):
            found = re.search(r"\$L=(\w)", m[2])
            language[m[1]] = found[1] if found else None
            continue
        m = LOCUS.match(line)
        if not m or m[2] != "P":
            continue
        if current is not None and (m[1] != page or "<%>" in m[3]):
            paragraphs.append((language[page], current))
            current = None
        if current is None:
            current, page = [], m[1]
        current.append(clean(m[3]))
        if "<$>" in m[3]:
            paragraphs.append((language[page], current))
            current = None
    if current is not None:
        paragraphs.append((language[page], current))
    return paragraphs


def glyphs(line):
    return sum(map(len, line))


def ratio(paragraphs):
    kept = [p for p in paragraphs if len(p) >= 3]
    final = [glyphs(p[-1]) for p in kept]
    other = [glyphs(line) for p in kept for line in p[:-1]]
    return len(kept), statistics.fmean(final) / statistics.fmean(other)


def letters(text):
    words = (re.sub(r"[^\w]|[\d_]", "", w) for w in text.lower().split())
    return [w for w in words if w]


def chapters(path):
    text = path.read_text(encoding="utf-8")
    out = []
    for body in re.findall(r"<div[^>]*type=['\"]chapter['\"][^>]*>(.*?)</div>", text, re.S):
        segs = re.findall(r"<seg[^>]*>(.*?)</seg>", body, re.S)
        out.append(letters(html.unescape(" ".join(segs))))
    return out


def wrap(words, widths, rng):
    lines, line, size, width = [], [], 0, rng.choice(widths)
    for w in words:
        if line and size + len(w) > width:
            lines.append(line)
            line, size, width = [], 0, rng.choice(widths)
        line.append(w)
        size += len(w)
    if line:
        lines.append(line)
    return lines


def latin_wrapped(chaps, widths, seed):
    rng = random.Random(seed)
    paragraphs = []
    for words in chaps:
        lines = wrap(words, widths, rng)
        if len(lines) >= 3:
            paragraphs.append(lines)
        if len(paragraphs) == 300:
            break
    return ratio(paragraphs)


def dante(path):
    text = path.read_text(encoding="utf-8")
    text = text.split("*** START OF", 1)[1].split("\n", 1)[1].split("*** END OF", 1)[0]
    stanzas = re.split(r"\n\s*\n", text)
    return [[letters(line) for line in s.split("\n") if letters(line)] for s in stanzas]


def pairs(words):
    return collections.Counter(w[i : i + 2] for w in words for i in range(len(w) - 1))


def js(a, b):
    na, nb = sum(a.values()), sum(b.values())
    total = 0.0
    for key in sorted(set(a) | set(b)):
        p, q = a[key] / na, b[key] / nb
        m = (p + q) / 2
        if p:
            total += p * math.log2(p / m) / 2
        if q:
            total += q * math.log2(q / m) / 2
    return total


def main():
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    rows = []
    paragraphs = voynich(dl / "ivtff" / "ZL3b-n.txt")
    by_language = {k: [p for lang, p in paragraphs if lang == k] for k in "AB"}
    for k in "AB":
        n, r = ratio(by_language[k])
        rows += [(f"t178_{k}_paragraphs", n), (f"t178_{k}_ratio", f"{r:.6f}")]

    widths = [
        glyphs(line)
        for k in "AB"
        for p in by_language[k]
        if len(p) >= 3
        for line in p[:-1]
    ]
    latin = chapters(dl / "bible" / "Latin.xml")
    draws = [latin_wrapped(latin, widths, seed) for seed in range(DRAWS)]
    values = [r for _, r in draws]
    rows += [
        ("t178_latin_paragraphs", draws[0][0]),
        ("t178_latin_ratio", f"{statistics.fmean(values):.6f}"),
        ("t178_latin_ratio_sd", f"{statistics.stdev(values):.6f}"),
    ]
    n, r = ratio(dante(dl / "verse" / "dante.txt"))
    rows += [("t178_dante_paragraphs", n), ("t178_dante_ratio", f"{r:.6f}")]

    words = {k: [w for p in by_language[k] for line in p for w in line] for k in "AB"}
    n = min(map(len, words.values()))
    words["latin"] = [w for c in latin for w in c][:n]
    words["italian"] = [w for c in chapters(dl / "bible" / "Italian.xml") for w in c][:n]
    words = {k: v[:n] for k, v in words.items()}
    half = n // 2
    comparisons = {"A_B": (words["A"], words["B"]), "latin_italian": (words["latin"], words["italian"])}
    for k in ("A", "B", "latin"):
        comparisons[f"{k}_halves"] = (words[k][:half], words[k][half : 2 * half])
    rows.append(("t181_words", n))
    for name, (a, b) in comparisons.items():
        rows.append((f"t181_js_{name}", f"{js(pairs(a), pairs(b)):.6f}"))
        rows.append((f"info_word_js_{name}", f"{js(collections.Counter(a), collections.Counter(b)):.6f}"))

    out.write_text("".join(f"{k}\t{v}\n" for k, v in rows), encoding="utf-8")


if __name__ == "__main__":
    main()
