"""T1532 first pass: recount of T152 from its report and task row.
Usage: t1532_recount.py DL OUT.csv"""

import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

SHIFTS = (-2, -1, 0, 1, 2)
DRAWS = 100
TYPE_WINDOW = 10000
CONTROL_WORDS = 35000
CONTROL_WIDTH = 9
UNITS = ("cth", "ckh", "cph", "cfh", "ch", "sh")


def to_glyphs(word):
    for i, unit in enumerate(UNITS):
        word = word.replace(unit, chr(0xF000 + i))
    return word


def clean(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*)(?::[^\]]*)*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m.group(1))), text)
    return [to_glyphs(w) for w in re.split(r"[.,\s]+", text) if w]


def voynich(path):
    lines = {"A": [], "B": []}
    language = None
    with open(path, encoding="utf-8") as handle:
        for raw in handle:
            if raw.startswith("#"):
                continue
            page = re.match(r"<(f[0-9A-Za-z]+)>\s", raw)
            if page:
                found = re.search(r"\$L=(\w)", raw)
                language = found.group(1) if found else None
                continue
            locus = re.match(r"<f[^.>]+\.[^,>]+,(.)(.)[^>]*>\s*(.*)", raw)
            if not locus or locus.group(2) != "P" or language not in lines:
                continue
            words = clean(locus.group(3))
            if words:
                lines[language].append(words)
    return lines


def bible(path):
    words = []
    for element in ET.parse(path).iter():
        if element.tag.rsplit("}", 1)[-1] == "seg" and element.text:
            words += re.findall(r"[^\W\d_]+", element.text.lower())
        if len(words) >= CONTROL_WORDS:
            break
    words = words[:CONTROL_WORDS]
    return [words[i:i + CONTROL_WIDTH] for i in range(0, len(words), CONTROL_WIDTH)]


def shift_line(words, s):
    flat = "".join(words)
    cuts, total = [], 0
    for word in words[:-1]:
        total += len(word)
        if 0 < total + s < len(flat):
            cuts.append(total + s)
    edges = [0] + cuts + [len(flat)]
    return [flat[a:b] for a, b in zip(edges, edges[1:])]


def shift(lines, s):
    return [shift_line(line, s) for line in lines]


def entropy(counts, total):
    return -sum(n / total * math.log2(n / total) for n in counts.values())


def mutual_information(pairs):
    total = len(pairs)
    return (entropy(Counter(a for a, _ in pairs), total)
            + entropy(Counter(b for _, b in pairs), total)
            - entropy(Counter(pairs), total))


def edge_pairs(lines):
    return [(a[-1], b[0]) for line in lines for a, b in zip(line, line[1:])]


def score(lines, seed):
    tokens = [word for line in lines for word in line]
    within = mutual_information([(w[i], w[i + 1]) for w in tokens for i in range(len(w) - 1)])
    edge = mutual_information(edge_pairs(lines))
    rng = random.Random(seed)
    copies = [list(line) for line in lines]
    draws = []
    for _ in range(DRAWS):
        for line in copies:
            rng.shuffle(line)
        draws.append(mutual_information(edge_pairs(copies)))
    mean = sum(draws) / DRAWS
    sd = math.sqrt(sum((d - mean) ** 2 for d in draws) / (DRAWS - 1))
    return {
        "tokens": len(tokens),
        "types": len(set(tokens[:TYPE_WINDOW])),
        "edge_mi": edge,
        "shuffle_mean": mean,
        "shuffle_sd": sd,
        "within_mi": within,
        "R": (edge - mean) / within,
    }


def texts(dl):
    currier = voynich(f"{dl}/ivtff/ZL3b-n.txt")
    latin = bible(f"{dl}/bible/Latin.xml")
    italian = bible(f"{dl}/bible/Italian.xml")
    return {
        "Latin": latin,
        "Latin+1": shift(latin, 1),
        "Italian-1": shift(italian, -1),
        "Voynich A": currier["A"],
        "Voynich B": currier["B"],
    }


def main(dl, out):
    fields = ("tokens", "types", "edge_mi", "shuffle_mean", "shuffle_sd", "within_mi", "R")
    rows = ["text,s,lines," + ",".join(fields)]
    for name, lines in texts(dl).items():
        for s in SHIFTS:
            result = score(shift(lines, s), f"{name}|{s}")
            values = [str(result[f]) if f in ("tokens", "types") else f"{result[f]:.6f}" for f in fields]
            rows.append(f"{name},{s},{len(lines)}," + ",".join(values))
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(rows) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
