"""Recount of the nest-order test. Usage: t1486_count.py IVTFF_FILE [keep|drop] [OUT]"""
import itertools
import random
import re
import sys
from collections import Counter, defaultdict

DRAWS = 10000
MIN_WORDS = 30


def load(path, braces):
    pages = {}
    name = None
    for line in open(path, encoding="utf-8", errors="replace"):
        head = re.match(r"<(f\d+[rv]\d?)>\s+<!(.*)>", line)
        if head:
            name = head[1]
            meta = dict(re.findall(r"\$(\w)=(\S+?)(?=\s|$)", head[2]))
            pages[name] = {"meta": meta, "words": []}
            continue
        locus = re.match(r"<f\d+[rv]\d?\.[^>]*>\s+(.*)", line)
        if not locus:
            continue
        text = locus[1].replace("<->", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{[^}]*\}", "", text) if braces == "drop" else text.replace("{", "").replace("}", "")
        pages[name]["words"] += [w for w in re.split(r"[.,\s]+", text) if w]
    return pages


def leaf_of(page):
    return int(re.match(r"f(\d+)", page)[1])


def layout(pages):
    """Sheets keyed by (quire, number); each holds leaf -> pages."""
    sheets = defaultdict(lambda: defaultdict(list))
    for name, page in pages.items():
        meta = page["meta"]
        if "Q" in meta and "B" in meta:
            sheets[meta["Q"], int(meta["B"])][leaf_of(name)].append(name)
    return sheets


def distance(a, b):
    """Chi-square of two letter counts over its degrees of freedom."""
    na, nb = sum(a.values()), sum(b.values())
    keys = sorted(set(a) | set(b))
    total = 0.0
    for k in keys:
        both = a[k] + b[k]
        for count, size in ((a[k], na), (b[k], nb)):
            expected = both * size / (na + nb)
            total += (count - expected) ** 2 / expected
    return total / (len(keys) - 1)


def leaf_pairs(pages):
    sheets = layout(pages)
    usable = {n for n, p in pages.items() if len(p["words"]) >= MIN_WORDS and "L" in p["meta"]}
    letters = {n: Counter("".join(pages[n]["words"])) for n in usable}
    found = []
    for (quire, s), first_leaves in sorted(sheets.items()):
        for (other, t), second_leaves in sorted(sheets.items()):
            if quire != other or s == t:
                continue
            a = min(first_leaves)
            for b in sorted(second_leaves)[1:]:
                by_language = defaultdict(list)
                for p, q in itertools.product(first_leaves[a], second_leaves[b]):
                    if p in usable and q in usable and pages[p]["meta"]["L"] == pages[q]["meta"]["L"]:
                        by_language[pages[p]["meta"]["L"]].append(distance(letters[p], letters[q]))
                for language, values in sorted(by_language.items()):
                    found.append({"quire": quire, "language": language, "sum": s + t,
                                  "x": abs(s - t), "y": sum(values) / len(values),
                                  "pages": len(values), "leaves": (a, b)})
    strata = defaultdict(list)
    for row in found:
        strata[row["quire"], row["language"], row["sum"]].append(row)
    return {k: v for k, v in sorted(strata.items()) if len({r["x"] for r in v}) > 1}


def slope_test(strata, seed=1):
    xs, groups, denominator = [], [], 0.0
    for rows in strata:
        mean = sum(r["x"] for r in rows) / len(rows)
        dx = [r["x"] - mean for r in rows]
        xs.append(dx)
        groups.append([r["y"] for r in rows])
        denominator += sum(d * d for d in dx)
    # the y means cancel because each stratum's dx sums to zero
    observed = sum(d * y for dx, ys in zip(xs, groups) for d, y in zip(dx, ys))
    rng = random.Random(seed)
    high = low = 0
    for _ in range(DRAWS):
        total = 0.0
        for dx, ys in zip(xs, groups):
            shuffled = ys[:]
            rng.shuffle(shuffled)
            total += sum(d * y for d, y in zip(dx, shuffled))
        high += total >= observed - 1e-12
        low += total <= observed + 1e-12
    return observed / denominator, (1 + high) / (DRAWS + 1), (1 + low) / (DRAWS + 1)


def seriation(pages, quire="M"):
    sheets = layout(pages)
    numbers = sorted(s for q, s in sheets if q == quire)
    members = {s: [p for names in sheets[quire, s].values() for p in names
                   if len(pages[p]["words"]) >= MIN_WORDS] for s in numbers}
    letters = {p: Counter("".join(pages[p]["words"])) for s in numbers for p in members[s]}
    between = {}
    for a, b in itertools.permutations(numbers, 2):
        values = [distance(letters[p], letters[q]) for p in members[a] for q in members[b]]
        between[a, b] = sum(values) / len(values)
    paths = [p for p in itertools.permutations(numbers) if p[0] < p[-1]]
    cost = {p: sum(between[a, b] for a, b in zip(p, p[1:])) for p in paths}
    nesting = tuple(numbers)
    rank = 1 + sum(c < cost[nesting] - 1e-12 for c in cost.values())
    return len(paths), rank, min(paths, key=cost.get)


def report(pages):
    strata = leaf_pairs(pages)
    lines = [f"strata\t{len(strata)}",
             f"leaf_pairs\t{sum(map(len, strata.values()))}",
             f"page_pairs\t{sum(r['pages'] for v in strata.values() for r in v)}"]
    for (quire, language, total), rows in strata.items():
        lines.append(f"stratum\t{quire}{language}{total}\t{sorted(r['x'] for r in rows)}")
    subsets = [("Voynich", lambda k: True), ("Voynich A only", lambda k: k[1] == "A"),
               ("Voynich B only", lambda k: k[1] == "B")]
    subsets += [(f"Voynich quire {q}", lambda k, q=q: k[0] == q) for q in sorted({k[0] for k in strata})]
    for name, keep in subsets:
        value, high, low = slope_test([v for k, v in strata.items() if keep(k)])
        lines.append(f"row\t{name}\t{value:+.3f}\t{high:.4f}\t{low:.4f}")
    count, rank, best = seriation(pages)
    lines.append(f"seriation\tpaths {count}\tnesting rank {rank}\tsmoothest {'-'.join(map(str, best))}")
    return lines


if __name__ == "__main__":
    out = "\n".join(report(load(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "keep"))) + "\n"
    if len(sys.argv) > 3:
        open(sys.argv[3], "w").write(out)
    else:
        sys.stdout.write(out)
