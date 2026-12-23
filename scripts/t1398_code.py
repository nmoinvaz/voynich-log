"""T062 recounted under its code's conventions. Arguments: ZL3b file, output folder, own draws."""

import csv
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from t1398_blind import exact_same_line, mid_types  # noqa: E402

CODE = {"unit": "window", "braces": "delete", "loci": "paragraph", "pages": "folios",
        "tokens": "letters", "denominator": "tokens"}

UNDO = {
    "braces": "keep",
    "loci": "all",
    "pages": "all",
    "tokens": "all",
    "denominator": "repeats",
}


def load(path, braces, loci, pages, tokens):
    head = r"<(f\d+[rv]\d?)>\s.*\$L=([AB])" if pages == "folios" else r"<(f\w+)>\s.*\$L=([AB])"
    kind = r"P\w?" if loci == "paragraph" else r"\w\w?"
    language, out = {}, {"A": {}, "B": {}}
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            found = re.match(head, raw)
            if found:
                language[found[1]] = found[2]
                continue
            found = re.match(r"<(f\w+)\.\d+,[@+*=~&]?" + kind + r">\s*(.*)", raw)
            if not found or found[1] not in language:
                continue
            page = found[1]
            text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", found[2].strip()).replace("<->", ".")
            text = re.sub(r"<[^>]*>", "", text)
            if braces == "delete":
                text = re.sub(r"\{[^}]*\}", "", text)
            else:
                text = re.sub(r"\{([^}]*)\}", r"\1", text)
            line = [w for w in text.replace(",", ".").split(".") if w]
            if tokens == "letters":
                line = [w for w in line if re.fullmatch(r"[a-z]+", w)]
            if line:
                out[language[page]].setdefault(page, []).append(line)
    return {k: list(v.values()) for k, v in out.items()}


def cut(page, unit):
    if unit == "line":
        return [len(line) for line in page]
    size = sum(len(line) for line in page)
    return [min(8, size - s) for s in range(0, size, 8)]


def segments(flat, lengths):
    start = 0
    for length in lengths:
        yield flat[start:start + length]
        start += length


def hits(flat, lengths, mid):
    total = 0
    for segment in segments(flat, lengths):
        found = [w for w in segment if w in mid]
        total += len(found) - len(set(found))
    return total


def measure(pages, unit, denominator, draws):
    mid = mid_types(pages)
    counts = Counter(w for p in pages for line in p for w in line)
    tokens = sum(n for w, n in counts.items() if w in mid)
    base = tokens if denominator == "tokens" else tokens - len(mid)
    flats = [[w for line in p for w in line] for p in pages]
    lengths = [cut(p, unit) for p in pages]
    observed = sum(hits(f, c, mid) for f, c in zip(flats, lengths))

    logged = []
    for seed in range(10):
        rng = random.Random(seed)
        logged.append(sum(hits(rng.sample(f, len(f)), c, mid) for f, c in zip(flats, lengths)))

    rng = random.Random(13980 + (unit == "line"))
    own = []
    for _ in range(draws):
        own.append(sum(hits(rng.sample(f, len(f)), c, mid) for f, c in zip(flats, lengths)))

    mean10 = sum(logged) / 10
    mean = sum(own) / draws
    sd = math.sqrt(sum((x - mean) ** 2 for x in own) / (draws - 1))
    exact = exact_same_line([list(segments(f, c)) for f, c in zip(flats, lengths)], mid)
    return {
        "pages": len(pages),
        "words": sum(counts.values()),
        "types": len(mid),
        "tokens": tokens,
        "observed": observed,
        "share": 100 * observed / base,
        "seeds_null_share": 100 * mean10 / base,
        "seeds_ratio": observed / mean10,
        "draws": draws,
        "null_share": 100 * mean / base,
        "null_share_sd": 100 * sd / base,
        "ratio": observed / mean,
        "exact_null_share": 100 * exact / base,
        "exact_ratio": observed / exact,
    }


def settings():
    for unit in ("window", "line"):
        base = {**CODE, "unit": unit}
        yield "code_logged", base
        for step, other in UNDO.items():
            yield "undo_" + step, {**base, step: other}


def main():
    path, out, draws = sys.argv[1], sys.argv[2], int(sys.argv[3])
    loaded, rows = {}, []
    for name, setting in settings():
        key = tuple(setting[k] for k in ("braces", "loci", "pages", "tokens"))
        if key not in loaded:
            loaded[key] = load(path, *key)
        for lang in "AB":
            result = measure(loaded[key][lang], setting["unit"], setting["denominator"], draws)
            rows.append({"unit": setting["unit"], "setting": name, "language": lang, **result})
    with open(f"{out}/code.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.6f}" if isinstance(v, float) else v for k, v in row.items()})


if __name__ == "__main__":
    main()
