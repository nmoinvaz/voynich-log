import csv
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

DRAWS = 5000
TARGET_DRAWS = 500
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|.")


def words_of(text):
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}']", "", text)
    text = re.sub(r"@\d+;", "?", text)
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]


def paragraphs(path):
    lang = current = None
    for raw in path.read_text(encoding="latin-1").splitlines():
        head = re.match(r"<f\w+>\s+<!(.*)>", raw)
        if head:
            found = re.search(r"\$L=([AB])", head.group(1))
            lang = found.group(1) if found else None
            continue
        locus = re.match(r"<f\w+\.\d+,.(P\w)[^>]*>\s+(.*)", raw)
        if not locus or lang is None:
            continue
        body = locus.group(2)
        if "<%>" in body or current is None:
            current = (lang, [])
        current[1].append(words_of(body))
        if "<$>" in body:
            yield current
            current = None


def mi(pairs):
    n = len(pairs)
    joint = Counter(pairs)
    left = Counter(a for a, _ in pairs)
    right = Counter(b for _, b in pairs)
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in joint.items())


def deranged(size, rng):
    order = list(range(size))
    if size < 2:
        return order
    while True:
        rng.shuffle(order)
        if all(i != j for i, j in enumerate(order)):
            return order


def null(ends, starts, strata, rng):
    observed = mi(list(zip(ends, starts)))
    values = []
    for _ in range(DRAWS):
        shuffled = list(starts)
        for members in strata:
            for slot, pick in zip(members, deranged(len(members), rng)):
                shuffled[slot] = starts[members[pick]]
        values.append(mi(list(zip(ends, shuffled))))
    mean = sum(values) / DRAWS
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (DRAWS - 1))
    return observed, mean, sd, (observed - mean) / sd


def main():
    source = Path(sys.argv[1])
    out = Path(sys.argv[2])
    paras = list(paragraphs(source))
    mid = {"A": set(), "B": set()}
    for lang, lines in paras:
        for line in lines:
            mid[lang].update(line[1:-1])

    openings = 0
    ends, stripped, whole, keys, langs = [], [], [], [], Counter()
    for number, (lang, lines) in enumerate(paras):
        for i in range(len(lines) - 1):
            if not lines[i] or not lines[i + 1]:
                continue
            openings += 1
            word = lines[i + 1][0]
            glyphs = GLYPH.findall(word)
            if len(glyphs) < 2 or word in mid[lang] or "".join(glyphs[1:]) not in mid[lang]:
                continue
            ends.append(GLYPH.findall(lines[i][-1])[-1])
            stripped.append(glyphs[1])
            whole.append(glyphs[0])
            keys.append((lang, number, i + 1 == len(lines) - 1))
            langs[lang] += 1

    groups = {}
    for slot, key in enumerate(keys):
        groups.setdefault(key, []).append(slot)
    strata = list(groups.values())

    rng = random.Random(1326)
    results = {"stripped": null(ends, stripped, strata, rng), "whole": null(ends, whole, strata, rng)}

    out.mkdir(parents=True, exist_ok=True)
    with open(out / "counts.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "value"])
        w.writerows([["paragraphs", len(paras)], ["openings", openings], ["pairs", len(ends)],
                     ["pairs_A", langs["A"]], ["pairs_B", langs["B"]], ["strata", len(strata)],
                     ["pairs_alone_in_stratum", sum(len(s) == 1 for s in strata)]])
        for name, (observed, mean, sd, z) in results.items():
            w.writerows([[f"mi_{name}", f"{observed:.6f}"], [f"null_mean_{name}", f"{mean:.6f}"],
                         [f"null_sd_{name}", f"{sd:.6f}"], [f"z_{name}", f"{z:.4f}"],
                         [f"oe_{name}", f"{observed / mean:.4f}"]])

    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T332", "recount", "tolerance", "deciding", "pass", "pass_3se", "source"])

        def exact(name, target, got, source):
            w.writerow([name, target, got, 0, "yes", "yes" if got == target else "no", "", source])

        exact("pairs", 553, len(ends), "results/t332.md:7-13;F356")
        exact("openings", 3311, openings, "F356")
        for name, target in (("stripped", -0.59), ("whole", -0.39)):
            z = results[name][3]
            own = math.sqrt((1 + z * z / 2) / DRAWS)
            tolerance = 4 * math.sqrt(own**2 + own**2 * DRAWS / TARGET_DRAWS) + 0.005
            gap = abs(z - target)
            w.writerow([f"z_{name}", target, f"{z:.3f}", f"{tolerance:.3f}", "yes",
                        "yes" if gap <= tolerance else "no", "yes" if gap <= 3 * own else "no",
                        "results/t332.md:13;F356"])
        call = "refuted" if results["stripped"][3] < 3 else "supported"
        w.writerow(["call", "refuted", call, 0, "yes", "yes" if call == "refuted" else "no", "",
                    "results/t332.md:16;F356"])

    for path in ("counts.csv", "checks.csv"):
        print((out / path).read_text())


main()
