#!/usr/bin/env python3
"""Recount of T413c from its report, following results/t1456/plan.md."""
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"
FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
DRAWS = 5000
SEED = 1456


def clean(text, keep_braces):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"@\d+;", "", text)
    text = re.sub(r"[{}]", "", text) if keep_braces else re.sub(r"\{[^}]*\}", "", text)
    words = (re.sub(r"[^a-z]", "", w.lower()) for w in re.split(r"[.,]", text))
    return [w for w in words if w]


def body_lines(path, keep_braces):
    """(language, [line words]) for each page with a language."""
    pages, paragraphs, current, lang = [], [], None, None

    def close_page():
        if lang not in ("A", "B"):
            return
        body = []
        for para in paragraphs:
            body += [clean(t, keep_braces) for t in para[2:-1] if "<->" not in t]
        pages.append((lang, body))

    for raw in path.read_text(encoding="latin-1").splitlines():
        if raw.startswith("#"):
            continue
        header = re.match(r"<f\w+>\s", raw)
        if header:
            close_page()
            found = re.search(r"\$L=(\w)", raw)
            lang, paragraphs, current = found and found.group(1), [], None
            continue
        locus = re.match(r"<f\w+\.\w+,[@+*=&~/!]P\w*(?:;\w)?>\s+(.*)", raw)
        if not locus:
            continue
        text = locus.group(1)
        if current is None or "<%>" in text:
            current = []
            paragraphs.append(current)
        current.append(text)
        if "<$>" in text:
            current = None
    close_page()
    return pages


def latin_words():
    xml = (DL / "bible/Latin.xml").read_text(encoding="utf-8")
    for seg in re.finditer(r"<seg [^>]*>(.*?)</seg>", xml, re.S):
        yield from re.findall(r"[a-z]+", seg.group(1).lower())


def pour(pages):
    source = latin_words()
    return [(lang, [[next(source) for _ in line] for line in body]) for lang, body in pages]


def plant(pages, rng):
    out = []
    for lang, body in pages:
        n, lines = len(body), []
        for j, line in enumerate(body):
            p = 0.25 * j / (n - 1) if n > 1 else 0.0
            inner = [
                "".join("i" if c == "e" and rng.random() < p else c for c in w)
                for w in line[1:-1]
            ]
            lines.append(line[:1] + inner + line[1:][-1:])
        out.append((lang, lines))
    return out


def halves(body):
    h = len(body) // 2
    if not h:
        return None
    sides = []
    for lines in (body[:h], body[-h:]):
        words = [UNIT.findall(w) for line in lines for w in line[1:-1]]
        if not words:
            return None
        sides.append(words)
    return sides


def t_value(values):
    n = len(values)
    mean = sum(values) / n
    var = sum((v - mean) ** 2 for v in values) / (n - 1)
    return mean / math.sqrt(var / n) if var else 0.0


def analyze(pages, lang):
    data = [s for s in (halves(b) for l, b in pages if l == lang) if s]
    total = Counter(u for sides in data for side in sides for w in side for u in w)
    glyphs = [g for g, _ in sorted(total.items(), key=lambda kv: (-kv[1], kv[0]))[:20]]
    diffs, lengths = [], []
    for top, bottom in data:
        shares, means = [], []
        for side in (top, bottom):
            count = Counter(u for w in side for u in w)
            size = sum(count.values())
            shares.append([count[g] / size for g in glyphs])
            means.append(size / len(side))
        diffs.append([b - t for t, b in zip(*shares)])
        lengths.append(means[1] - means[0])
    columns = list(zip(*diffs))
    ts = [t_value(c) for c in columns]
    s_obs = sum(t * t for t in ts)
    n = len(data)
    length = sum(lengths) / n

    # sum of squares is unchanged by sign flips, so each draw needs only the column sums
    squares = [sum(v * v for v in c) for c in columns]
    rng = random.Random(SEED)
    hits_s = hits_len = 0
    for _ in range(DRAWS):
        signs = [1 if rng.random() < 0.5 else -1 for _ in range(n)]
        s = 0.0
        for column, sq in zip(columns, squares):
            mean = math.sumprod(signs, column) / n
            var = (sq - n * mean * mean) / (n - 1)
            if var > 0:
                s += mean * mean * n / var
        hits_s += s >= s_obs - 1e-9
        hits_len += abs(math.sumprod(signs, lengths) / n) >= abs(length) - 1e-12

    top4 = sorted(zip(glyphs, ts), key=lambda gt: -abs(gt[1]))[:4]
    shift = {g: 100 * sum(c) / n for g, c in zip(glyphs, columns)}
    return {
        "pages": n,
        "S": s_obs,
        "p": (1 + hits_s) / (DRAWS + 1),
        "length": length,
        "p_length": (1 + hits_len) / (DRAWS + 1),
        "top4": top4,
        "i_shift": shift.get("i", 0.0),
    }


def rows():
    for keep in (True, False):
        loader = "keep" if keep else "delete"
        parsed = {name: body_lines(DL / "ivtff" / f, keep) for name, f in FILES.items()}
        latin = pour(parsed["ZL"])
        texts = [("latin", latin), ("planted", plant(latin, random.Random(SEED)))]
        texts += list(parsed.items())
        for name, pages in texts:
            for lang in "AB":
                yield loader, name, lang, analyze(pages, lang)


def main():
    print("loader\ttext\tlayout\tpages\tS\tp\tlength\tp_length\ttop4\ti_shift_points")
    for loader, name, lang, r in rows():
        top4 = " ".join(f"{g}:{t:+.1f}" for g, t in r["top4"])
        print(
            f"{loader}\t{name}\t{lang}\t{r['pages']}\t{r['S']:.1f}\t{r['p']:.4f}\t"
            f"{r['length']:+.3f}\t{r['p_length']:.4f}\t{top4}\t{r['i_shift']:+.2f}",
            flush=True,
        )


if __name__ == "__main__":
    sys.exit(main())
