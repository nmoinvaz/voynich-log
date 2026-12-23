"""Blind recount of T062. Arguments: ZL3b file, output folder, number of shuffles."""

import csv
import math
import random
import re
import sys
from collections import Counter

PAGE = re.compile(r"^<(f[0-9a-zA-Z]+)>\s*(.*)$")
LOCUS = re.compile(r"^<(f[0-9a-zA-Z]+)\.[0-9a-zA-Z]+,.(.)[^>]*>\s*(.*)$")


def words(text, braces="keep", comma=True):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".")
    text = re.sub(r"<[^>]*>", "", text)
    assert "<" not in text and ">" not in text, text
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if braces == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    text = text.replace(",", "." if comma else "")
    return [w for w in (p.strip() for p in text.split(".")) if w]


def load(path, braces="keep", comma=True, paragraphs=False, drop_unsure=False):
    pages = {"A": [], "B": []}
    language = {}
    current = None
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            if not raw.startswith("<"):
                continue
            locus = LOCUS.match(raw)
            if locus:
                name, kind, text = locus.groups()
                assert name == current, raw
                lang = language[name]
                if lang not in pages or (paragraphs and kind != "P"):
                    continue
                line = words(text, braces, comma)
                if drop_unsure:
                    line = [w for w in line if "?" not in w]
                if line:
                    pages[lang][-1].append(line)
                continue
            page = PAGE.match(raw)
            assert page, raw
            current = page.group(1)
            found = re.search(r"\$L=(\w)", page.group(2))
            language[current] = found.group(1) if found else None
            if language[current] in pages:
                pages[language[current]].append([])
    return {k: [p for p in v if p] for k, v in pages.items()}


def mid_types(pages, extra=()):
    counts = Counter(w for p in list(pages) + list(extra) for line in p for w in line)
    return {w for w, n in counts.items() if 5 <= n <= 99}


def same_line(page, mid):
    total = 0
    for line in page:
        hits = [w for w in line if w in mid]
        total += len(hits) - len(set(hits))
    return total


def sliding(page, mid):
    last = {}
    total = 0
    for i, w in enumerate(w for line in page for w in line):
        if w in mid:
            if w in last and i - last[w] <= 7:
                total += 1
            last[w] = i
    return total


def blocks(page, mid):
    flat = [w for line in page for w in line]
    return same_line([flat[i:i + 8] for i in range(0, len(flat), 8)], mid)


MEASURES = {"line": same_line, "window_sliding": sliding, "window_blocks": blocks}


def exact_same_line(pages, mid):
    expected = 0.0
    for page in pages:
        counts = Counter(w for line in page for w in line if w in mid)
        size = sum(len(line) for line in page)
        for length, lines in sorted(Counter(len(line) for line in page).items()):
            for k, types in sorted(Counter(counts.values()).items()):
                absent = math.comb(size - k, length) / math.comb(size, length)
                expected += lines * types * (k * length / size - (1 - absent))
    return expected


def shuffled(pages, mid, measure, draws, seed):
    rng = random.Random(seed)
    flats = [[w for line in p for w in line] for p in pages]
    out = []
    for _ in range(draws):
        total = 0
        for page, flat in zip(pages, flats):
            perm = flat[:]
            rng.shuffle(perm)
            start = 0
            lines = []
            for line in page:
                lines.append(perm[start:start + len(line)])
                start += len(line)
            total += measure(lines, mid)
        out.append(total)
    return out


def count(pages, mid, measure_name, draws, seed, denominator="repeats"):
    measure = MEASURES[measure_name]
    counts = Counter(w for p in pages for line in p for w in line)
    present = [w for w in counts if w in mid]
    tokens = sum(counts[w] for w in present)
    repeats = tokens - len(present)
    base = repeats if denominator == "repeats" else tokens
    observed = sum(measure(p, mid) for p in pages)
    nulls = shuffled(pages, mid, measure, draws, seed)
    mean = sum(nulls) / draws
    sd = math.sqrt(sum((x - mean) ** 2 for x in nulls) / (draws - 1))
    exact = exact_same_line(pages, mid) if measure_name == "line" else None
    return {
        "pages": len(pages),
        "lines": sum(len(p) for p in pages),
        "words": sum(counts.values()),
        "types": len(present),
        "tokens": tokens,
        "repeats": repeats,
        "observed": observed,
        "share": 100 * observed / base,
        "draws": draws,
        "null_mean": mean,
        "null_sd": sd,
        "null_share": 100 * mean / base,
        "exact_null_share": "" if exact is None else 100 * exact / base,
        "ratio": observed / mean,
        "exact_ratio": "" if exact is None else observed / exact,
    }


VARIANTS = [
    ("primary", {}, {}),
    ("all_tokens_denominator", {}, {"denominator": "tokens"}),
    ("braces_deleted", {"braces": "delete"}, {}),
    ("paragraphs_only", {"paragraphs": True}, {}),
    ("unsure_words_dropped", {"drop_unsure": True}, {}),
    ("comma_joins", {"comma": False}, {}),
    ("pooled_frequencies", {}, {"pooled": True}),
    ("window_sliding", {}, {"measure_name": "window_sliding"}),
    ("window_blocks", {}, {"measure_name": "window_blocks"}),
]


def main():
    path, out, draws = sys.argv[1], sys.argv[2], int(sys.argv[3])
    rows = []
    for name, loading, counting in VARIANTS:
        data = load(path, **loading)
        for i, lang in enumerate("AB"):
            extra = data["B" if lang == "A" else "A"] if counting.get("pooled") else ()
            result = count(data[lang], mid_types(data[lang], extra),
                           counting.get("measure_name", "line"), draws, 1398 * 10 + i,
                           counting.get("denominator", "repeats"))
            rows.append({"variant": name, "language": lang, **result})
    with open(f"{out}/blind.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.6f}" if isinstance(v, float) else v for k, v in row.items()})


if __name__ == "__main__":
    main()
