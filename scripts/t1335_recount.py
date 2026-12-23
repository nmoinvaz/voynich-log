"""Recount of T724's restart pairs after a plant stem; steps are in results/t1335/plan.md."""
import json
import math
import random
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff"
READINGS = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
CLASSES = ["q", "C", "H", "o", "d", "y", "s", "t", "k", "p", "f", "X"]
PAIRS = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "C"), ("q", "H")]
PAIR_NAMES = ["y>o", "y>d", "o>q", "d>q", "s>q", "q>ch", "q>sh"]
SEVEN = set(PAIRS)
ROWS = ["post", "open", "own", "openers"]
LOCUS = re.compile(r"^<(f[^.>]+)\.[0-9]+[a-z]?,.([^>]+)>\s+(.*?)\s*$")
EXCHANGES = 10000
BOOTSTRAPS = 2000


def words(text):
    return [w for w in re.split(r"[.,\s]+", text) if w]


def clean(text):
    text = text.replace("<~>", ".").replace("<->", "\t")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = re.sub(r"@[0-9]+;", "?", text)
    return text.split("\t")


def glyph_class(word):
    if word.startswith("ch"):
        return "C"
    if word.startswith("sh"):
        return "H"
    return word[0] if word[0] in "qodystkpf" else "X"


def parse(path):
    """Lines of paragraph loci, grouped by paragraph."""
    paragraphs, current, page_now = [], [], None
    for raw in path.read_text(encoding="utf-8").splitlines():
        m = LOCUS.match(raw)
        if not m or not m[2].startswith("P"):
            continue
        page, text = m[1], m[3]
        if current and (page != page_now or "<%>" in text):
            paragraphs.append((page_now, current))
            current = []
        page_now = page
        segments = clean(text)
        head = words(segments[0])
        tail = words(" ".join(segments[1:]))
        first_tail = next((w for s in segments[1:] for w in words(s)), None)
        split = len(segments) > 1 and bool(head) and bool(tail)
        everything = head + tail
        current.append((everything[0] if everything else None, first_tail if split else None))
        if "<$>" in text:
            paragraphs.append((page_now, current))
            current = []
    if current:
        paragraphs.append((page_now, current))
    return paragraphs


def units_of(paragraphs):
    """{page: [{row: (upper class, lower class)}]} in file order."""
    pages = {}
    for page, lines in paragraphs:
        for (open_a, post_a), (open_b, post_b) in zip(lines, lines[1:]):
            if post_a is None or post_b is None:
                continue
            low = glyph_class(post_b)
            pages.setdefault(page, []).append({
                "post": (glyph_class(post_a), low),
                "open": (glyph_class(open_a), low),
                "own": (glyph_class(open_b), low),
                "openers": (glyph_class(open_a), glyph_class(open_b)),
            })
    return pages


def page_stats(units):
    """One page's observed and exact expected seven-pair and same-glyph counts."""
    n = len(units)
    up = Counter(u for u, _ in units)
    low = Counter(w for _, w in units)
    seen = Counter(units)
    return {
        "o": sum(seen[p] for p in PAIRS),
        "e": sum(up[a] * low[b] for a, b in PAIRS) / n,
        "pair_o": [seen[p] for p in PAIRS],
        "pair_e": [up[a] * low[b] / n for a, b in PAIRS],
        "same_o": [seen[c, c] for c in CLASSES],
        "same_e": [up[c] * low[c] / n for c in CLASSES],
    }


def exchange_null(pages, observed):
    rng = random.Random(724)
    ups = [[u for u, _ in page] for page in pages]
    lows = [[w for _, w in page] for page in pages]
    total = squares = above = 0
    for _ in range(EXCHANGES):
        count = 0
        for up, low in zip(ups, lows):
            shuffled = low[:]
            rng.shuffle(shuffled)
            count += sum(pair in SEVEN for pair in zip(up, shuffled))
        total += count
        squares += count * count
        above += count >= observed
    mean = total / EXCHANGES
    sd = math.sqrt(squares / EXCHANGES - mean * mean)
    return (1 + above) / (EXCHANGES + 1), mean, sd


def percentile(ordered, q):
    at = (len(ordered) - 1) * q
    lo = math.floor(at)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (at - lo)


def bootstrap(stats, seed):
    rng = random.Random(seed)
    cells = [(s["o"], s["e"]) for s in stats]
    ratios = []
    for _ in range(BOOTSTRAPS):
        o = e = 0.0
        for a, b in rng.choices(cells, k=len(cells)):
            o += a
            e += b
        ratios.append(o / e)
    ratios.sort()
    return percentile(ratios, 0.025), percentile(ratios, 0.975)


def score(pages, row):
    units = [[u[row] for u in page] for page in pages.values()]
    stats = [page_stats(page) for page in units]
    o = sum(s["o"] for s in stats)
    e = sum(s["e"] for s in stats)
    p, mean, sd = exchange_null(units, o)
    if abs(mean - e) > 4 * sd / math.sqrt(EXCHANGES):
        sys.exit(f"{row}: simulated mean {mean} is not the exact {e}")
    lo, hi = bootstrap(stats, 724)
    spread = [bootstrap(stats, seed) for seed in range(1001, 1021)]
    summed = lambda key, size: [sum(s[key][i] for s in stats) for i in range(size)]
    same_o, same_e = summed("same_o", len(CLASSES)), summed("same_e", len(CLASSES))
    return {
        "o": o, "e": e, "oe": o / e, "p": p, "null_mean": mean, "null_sd": sd,
        "lo": lo, "hi": hi,
        "lo_se": statistics.stdev(x for x, _ in spread),
        "hi_se": statistics.stdev(x for _, x in spread),
        "pair_o": dict(zip(PAIR_NAMES, summed("pair_o", len(PAIRS)))),
        "pair_e": dict(zip(PAIR_NAMES, summed("pair_e", len(PAIRS)))),
        "same_o": dict(zip(CLASSES, same_o)),
        "same_e": dict(zip(CLASSES, same_e)),
        "same_total_o": sum(same_o), "same_total_e": sum(same_e),
        "same_oe": sum(same_o) / sum(same_e),
    }


def call(rows):
    up = {r: rows[r]["o"] > rows[r]["e"] and rows[r]["p"] < 0.05 for r in ("post", "open", "own")}
    if up["post"] and not up["open"] and not up["own"]:
        return "glance"
    if up["open"] and rows["open"]["oe"] >= rows["post"]["oe"]:
        return "recall"
    if up["own"]:
        return "own-line"
    return "mixed"


def main(out):
    result = {}
    for name, file in READINGS.items():
        pages = units_of(parse(DATA / file))
        rows = {row: score(pages, row) for row in ROWS}
        result[name] = {"units": sum(map(len, pages.values())), "pages": len(pages),
                        "verdict": call(rows), "rows": rows}
    Path(out).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    for name, r in result.items():
        print(name, r["units"], r["pages"], r["verdict"])
        for row in ROWS:
            x = r["rows"][row]
            print(f"  {row:8} {x['o']:4} {x['e']:.2f} {x['oe']:.3f} {x['lo']:.3f}-{x['hi']:.3f} "
                  f"p {x['p']:.4f} same {x['same_total_o']}/{x['same_total_e']:.1f} {x['same_oe']:.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
