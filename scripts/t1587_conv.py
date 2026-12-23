"""T1587 recount under the reviewed code's conventions. Arguments: data folder, output folder, seeds.
T1587_BLIND in the environment names conventions to put back to the blind reading."""
import math
import os
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1587_count as count

BLIND = set(filter(None, os.environ.get("T1587_BLIND", "").split(",")))


def load(path, drop_braced=False):
    pages, keep = {}, set()
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head = re.match(r"<(f[^.>,]+)>\s*(.*)", raw)
        if head:
            numbered = re.fullmatch(r"f\d+[rv]\d?", head.group(1)) or "rosettes" in BLIND
            if numbered and re.search(r"\$L=[AB]\b", head.group(2)):
                keep.add(head.group(1))
            continue
        locus = re.match(r"<(f[^.>]+)\.[^,>]+,(.)P\w?>\s*(.*)", raw)
        if not locus or locus.group(1) not in keep:
            continue
        page, marker, text = locus.groups()
        if marker == "/" and "slash" not in BLIND:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
        text = re.sub(r"<->|<~>" if "tilde" in BLIND else r"<->", " | ", text)
        start = "<%>" in text or (marker == "@" and "atstart" not in BLIND)
        end = "<$>" in text
        text = re.sub(r"<[^>]*>", "", text)
        if drop_braced:
            text = re.sub(r"\{[^}]*\}", "", text)
        text = re.sub(r"[{}]", "", text).replace(".", " ").replace(",", " ")
        if "apostrophe" in BLIND:
            text = text.replace("'", "")
        if "case" in BLIND:
            text = text.lower()
        words, gap_before, gap = [], [], False
        for item in text.split():
            if item == "|":
                gap = True
                continue
            if re.fullmatch("[a-z]+", item):
                words.append(tuple(count.GLYPH.findall(item)))
            elif "unreadable" in BLIND:
                words.append(None)
            else:
                continue
            gap_before.append(gap and len(words) > 1)
            gap = False
        if words:
            pages.setdefault(page, []).append((words, gap_before, start, end))
    return list(pages.values())


def excess_test(tokens, side, glyphs, seed, draws=500):
    groups = count.group(tokens, side)
    every = sorted({count.split(word, side)[0] for word, _ in tokens})
    pairs = [count.split(word, side) for word, _ in tokens]
    labels = [label for _, label in tokens]
    alpha = 0.0 if "smoothing" in BLIND else 0.5

    def statistic(current):
        x, matched = dict.fromkeys(glyphs, 0.0), 0
        for members in groups:
            line = [pairs[i][0] for i in members if current[i] == "line"]
            if not line:
                continue
            inside = Counter(pairs[i][0] for i in members if current[i] == "in")
            n = sum(inside.values())
            if not n:
                continue
            matched += len(line)
            for g in glyphs:
                x[g] += line.count(g) - len(line) * (inside[g] + alpha) / (n + alpha * len(every))
        if "share" in BLIND:
            return x, matched
        return {g: v / max(matched, 1) for g, v in x.items()}, matched

    observed, matched = statistic(labels)
    rng = random.Random(seed)
    values = {g: [] for g in glyphs}
    for _ in range(draws):
        x, _ = statistic(count.shuffled_labels(labels, groups, rng))
        for g in glyphs:
            values[g].append(x[g])
    scale = matched if "share" in BLIND else 1
    result = {"matched": matched}
    for g in glyphs:
        mean = sum(values[g]) / draws
        sd = math.sqrt(sum((v - mean) ** 2 for v in values[g]) / draws)
        result[g] = {"excess": (observed[g] - mean) / scale, "sd_x": sd * (1 if scale > 1 else matched),
                     "z": (observed[g] - mean) / sd if sd else 0.0}
    return result


count.load = load
count.excess_test = excess_test

if __name__ == "__main__":
    count.main()
