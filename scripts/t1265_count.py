"""Recount of T619 from its stated rule. Usage: t1265_count.py IVTFF_DIR OUT_DIR"""
import bisect
import csv
import math
import os
import random
import re
import sys
from collections import defaultdict
from fractions import Fraction

FILES = (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))
MATCHES = ("Frame", "Frame + section", "Frame + section + q", "Frame + page + q")
MC_DRAWS = 20000
CONTROL_DRAWS = 400
SEED = 1265


def parse(path):
    """Yield (page, section, segments) per paragraph locus; segments are joined by '.' only."""
    page, section = None, "?"
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            head = re.match(r"<(f\w+)>\s+(.*)", raw)
            if head:
                page = head.group(1)
                lang = re.search(r"\$L=(\w)", head.group(2))
                section = lang.group(1) if lang else "?"
                continue
            locus = re.match(r"<f\w+\.\w+,.(\w)\w*(?:;\w)?>\s*(.*)", raw)
            if not locus or locus.group(1) != "P":
                continue
            text = locus.group(2).strip()
            text = re.sub(r"<[-~]>", ",", text)
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
            text = text.replace("{", "").replace("}", "")
            yield page, section, [seg.split(",") for seg in text.split(".")]


def slots(path):
    records, lines = [], 0
    for page, section, segments in parse(path):
        # (word, linked to the previous retained word by ordinary spaces only)
        words, linked = [], True
        for i, segment in enumerate(segments):
            for j, word in enumerate(segment):
                if j:
                    linked = False
                if re.fullmatch("[a-z]+", word):
                    words.append((word, linked))
                    linked = True
        if not words:
            continue
        lines += 1
        share = Fraction(sum(w.startswith("q") for w, _ in words), len(words))
        for (word, _), (following, ok) in zip(words, words[1:]):
            if not ok:
                continue
            found = [m.start() for m in re.finditer("(?=[cs]h)", word)]
            for at in found:
                records.append((word[:at] + "*" + word[at + 1:], section, page, share,
                                word[at] == "s", following[0] == "q", len(found) == 1))
    return records, lines


def key_of(record, match):
    frame, section, page, share = record[:4]
    return ((frame,), (frame, section), (frame, section, share), (frame, page, share))[match]


def tabulate(records, marks, match):
    groups = defaultdict(lambda: [0, 0, 0, 0])  # sh slots, ch slots, q after sh, q after ch
    for record, mark in zip(records, marks):
        g = groups[key_of(record, match)]
        g[0 if mark else 1] += 1
        if record[5]:
            g[2 if mark else 3] += 1
    return [g for g in groups.values() if g[0] and g[1]]


def stat(groups):
    num = var = den = 0.0
    for a, b, x, y in groups:
        n, q = a + b, x + y
        num += x - a * q / n
        den += a * b / n
        var += a * b * q * (n - q) / (n * n * (n - 1))
    gap, sd = num / den, math.sqrt(var) / den
    return gap, sd, gap / sd


def monte_carlo(groups, rng):
    observed = fixed = 0
    tables = []
    for a, b, x, y in groups:
        n, q = a + b, x + y
        observed += x
        low, high = max(0, q - b), min(a, q)
        if low == high:
            fixed += low
            continue
        total = math.comb(n, a)
        acc, cdf = 0, []
        for k in range(low, high):
            acc += math.comb(q, k) * math.comb(n - q, a - k)
            cdf.append(acc / total)
        tables.append((low, cdf))
    draws = [fixed] * MC_DRAWS
    uniform, find = rng.random, bisect.bisect_right
    for low, cdf in tables:
        draws = [d + low + find(cdf, uniform()) for d in draws]
    mean = sum(draws) / MC_DRAWS
    sd = math.sqrt(sum((d - mean) ** 2 for d in draws) / (MC_DRAWS - 1))
    return (observed - mean) / sd


def shuffle_within(records, marks, match, rng):
    cells = defaultdict(list)
    for i, record in enumerate(records):
        cells[key_of(record, match)].append(i)
    out = list(marks)
    for members in cells.values():
        values = [marks[i] for i in members]
        rng.shuffle(values)
        for i, value in zip(members, values):
            out[i] = value
    return out


def controls(records, rng):
    marks = [r[4] for r in records]
    passes = [0, 0, 0]
    for _ in range(CONTROL_DRAWS):
        base = shuffle_within(records, marks, 1, rng)
        pair = [m or (r[5] and rng.random() < .35) for r, m in zip(records, base)]
        register = [m or (r[3] >= Fraction(1, 5) and rng.random() < .65)
                    for r, m in zip(records, base)]
        passes[0] += stat(tabulate(records, pair, 2))[2] >= 3
        passes[1] += (stat(tabulate(records, register, 1))[2] >= 3
                      and abs(stat(tabulate(records, register, 2))[2]) < 3)
        passes[2] += abs(stat(tabulate(records, base, 2))[2]) < 3
    return passes


def main(data, out):
    rows, control_rows = [], []
    for name, filename in FILES:
        records, lines = slots(os.path.join(data, filename))
        single = [r for r in records if r[6]]
        print(name, "lines", lines, "slots", len(records), "single", len(single), flush=True)
        for match, label in enumerate(MATCHES):
            for pool, subset in (("all", records), ("single", single)):
                if pool == "all" and match:
                    continue
                groups = tabulate(subset, [r[4] for r in subset], match)
                gap, sd, z = stat(groups)
                z_mc = monte_carlo(groups, random.Random(SEED))
                rows.append([name, label, pool, sum(a + b for a, b, _, _ in groups), len(groups),
                             f"{100 * gap:.6f}", f"{100 * sd:.6f}", f"{z:.6f}", f"{z_mc:.6f}"])
                print(rows[-1], flush=True)
        passes = controls(single, random.Random(SEED))
        control_rows.append([name, CONTROL_DRAWS] + passes)
        print(name, "controls", passes, flush=True)
    os.makedirs(out, exist_ok=True)
    for filename, header, body in (
            ("counts.csv", "reading match pool slots groups gap sd z z_mc", rows),
            ("controls.csv", "reading draws pair register shuffled", control_rows)):
        with open(os.path.join(out, filename), "w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(header.split())
            writer.writerows(body)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
