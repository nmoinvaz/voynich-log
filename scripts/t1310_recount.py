"""First-pass recount of T348 from results/t1310/plan.md: t1310_recount.py IVTFF_DIR OUT_DIR [BATCHES]"""
import hashlib
import json
import math
import operator
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROWS = ("openings", "postgap", "above", "index", "shift")
FILES = ("ZL3b-n", "IT2a-n")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")


def parse(path):
    """Paragraphs of (page, line number, blocks); a block is a list of words, a word a glyph list."""
    paragraphs, current, page = [], [], None

    def close():
        if current:
            paragraphs.append(current[:])
            current.clear()

    for number, raw in enumerate(path.read_text(encoding="latin-1").splitlines(), 1):
        if raw.startswith("#"):
            continue
        header = re.match(r"<(f[^.>,]+)>", raw)
        if header:
            close()
            page = header.group(1)
            continue
        locus = re.match(r"<([^.>]+)\.[^,>]+,(.)(.)[^>]*>\s*(.*)", raw)
        if not locus or locus.group(3) != "P":
            continue
        text = re.sub(r"<[!@].*?>", "", locus.group(4))
        starts, ends = "<%>" in text, "<$>" in text
        text = text.replace("<%>", "").replace("<$>", "").replace("<~>", ".")
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"[{}'\s]", "", text)
        blocks = []
        for part in text.split("<->"):
            if "<" in part:
                raise SystemExit(f"{path.name}:{number}: unhandled tag in {part!r}")
            words = [GLYPH.findall(w) for w in re.split(r"[.,]", part) if w]
            if words:
                blocks.append(words)
        if starts:
            close()
        if blocks:
            current.append((locus.group(1), number, blocks))
        if ends:
            close()
    close()
    return paragraphs


def covering(words, offset):
    end = 0
    for word in words:
        end += len(word)
        if offset < end:
            return word
    return words[-1]


def pairs(paragraphs):
    out = {row: [] for row in ROWS}
    for paragraph in paragraphs:
        for (page, _, upper), (other, _, lower) in zip(paragraph, paragraph[1:]):
            assert page == other

            def add(row, a, b):
                if a[0] != "?" and b[0] != "?":
                    out[row].append((page, a[0], b[0]))

            add("openings", upper[0][0], lower[0][0])
            for a, b in zip(upper[1:], lower[1:]):
                add("postgap", a[0], b[0])
            if len(upper) > 1 or len(lower) > 1:
                continue
            a_words, b_words = upper[0], lower[0]
            length = sum(map(len, a_words))
            offset = 0
            for i, word in enumerate(b_words):
                if i:
                    add("above", covering(a_words, offset), word)
                    if i < len(a_words):
                        add("index", a_words[i], word)
                    add("shift", covering(a_words, (offset + length // 2) % length), word)
                offset += len(word)
    return out


def exact_page(upper, lower):
    """Observed hits and the exact mean and variance of hits when lower is permuted."""
    n = len(upper)
    u, l = Counter(upper), Counter(lower)
    total = sum(u[g] * l[g] for g in u)
    mean = total / n
    var = 0.0
    if n > 1:
        grand = total / (n * n)
        for g, ug in u.items():
            for h, lh in l.items():
                d = (g == h) - l[g] / n - u[h] / n + grand
                var += ug * lh * d * d
        var /= n - 1
    return sum(map(operator.eq, upper, lower)), mean, var


def split(pages, rng):
    order = list(pages)
    rng.shuffle(order)
    return set(order[: len(order) // 2])


def ratio(parts):
    o, e, v = (math.fsum(x) for x in zip(*parts))
    return o, o / e, (o - e) / math.sqrt(v)


def measure(items, half1, pages, seed, batches):
    by_page = {}
    for page, a, b in items:
        entry = by_page.setdefault(page, ([], []))
        entry[0].append(a)
        entry[1].append(b)
    exact = {p: exact_page(*by_page[p]) for p in sorted(by_page)}
    groups = {
        "all": sorted(by_page),
        "half1": [p for p in sorted(by_page) if p in half1],
        "half2": [p for p in sorted(by_page) if p not in half1],
    }
    draws = {g: [] for g in groups}
    for batch in range(batches):
        rng = random.Random(f"1310:{seed}:{batch}")
        work = [(p in half1, by_page[p][0], by_page[p][1][:]) for p in sorted(by_page)]
        for _ in range(1000):
            h1 = h2 = 0
            for first, upper, lower in work:
                rng.shuffle(lower)
                hits = sum(map(operator.eq, upper, lower))
                if first:
                    h1 += hits
                else:
                    h2 += hits
            draws["half1"].append(h1)
            draws["half2"].append(h2)
            draws["all"].append(h1 + h2)

    spread = {g: ([], []) for g in ("half1", "half2")}
    rng = random.Random(f"1310:{seed}:splits")
    for _ in range(1000):
        chosen = split(pages, rng)
        for g, want in (("half1", True), ("half2", False)):
            _, oe, z = ratio([exact[p] for p in exact if (p in chosen) == want])
            spread[g][0].append(oe)
            spread[g][1].append(z)

    def sd(xs):
        mean = math.fsum(xs) / len(xs)
        return math.sqrt(math.fsum((x - mean) ** 2 for x in xs) / (len(xs) - 1))

    result = {}
    for group, names in groups.items():
        o, oe_exact, z_exact = ratio([exact[p] for p in names])
        m = math.fsum(draws[group]) / len(draws[group])
        s = sd(draws[group])
        n = sum(len(by_page[p][0]) for p in names)
        z = (o - m) / s
        row = {
            "n": n, "O": int(o), "E": m, "sd": s, "oe": o / m, "z": z,
            "oe_exact": oe_exact, "z_exact": z_exact,
            "se_oe": o / m * s / m / math.sqrt(1000),
            "se_z": math.sqrt((1 + z * z / 2) / 1000),
        }
        if group in spread:
            row["split_sd_oe"] = sd(spread[group][0])
            row["split_sd_z"] = sd(spread[group][1])
        result[group] = row
    return result


def main():
    data, out = Path(sys.argv[1]), Path(sys.argv[2])
    batches = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    out.mkdir(parents=True, exist_ok=True)
    report = {}
    for name in FILES:
        path = data / f"{name}.txt"
        paragraphs = parse(path)
        pages = sorted({line[0] for paragraph in paragraphs for line in paragraph})
        half1 = split(pages, random.Random(348))
        rows = pairs(paragraphs)
        report[name] = {
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "paragraphs": len(paragraphs),
            "lines": sum(map(len, paragraphs)),
            "pages": len(pages),
            "rows": {row: measure(rows[row], half1, pages, f"{name}:{row}", batches) for row in ROWS},
        }
    (out / "counts.json").write_text(json.dumps(report, indent=1) + "\n")
    for name, entry in report.items():
        print(name, entry["paragraphs"], "paragraphs", entry["lines"], "lines", entry["pages"], "pages")
        for row, groups in entry["rows"].items():
            print(f"  {row:8}", "  ".join(
                f"{g} n={v['n']} {v['oe']:.3f} z={v['z']:.2f}" for g, v in groups.items()))


if __name__ == "__main__":
    main()
