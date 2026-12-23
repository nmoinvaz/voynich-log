"""Blind recount of the parts of T450 that its reports state, before reading its code."""
import collections
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1593_lull import streams, table_facts  # noqa: E402

DL = os.path.expanduser("~/Source/voynich-log/dl/")
GROUP = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")


def voynich(language):
    lines, lang = [], None
    for raw in open(DL + "ivtff/ZL3b-n.txt", encoding="latin-1"):
        page = re.match(r"<f\w+>\s+<!(.*)>", raw)
        if page:
            found = re.search(r"\$L=(\w)", page.group(1))
            lang = found.group(1) if found else None
            continue
        locus = re.match(r"<f\w+\.\w+,.(\w)\w>\s+(.*)", raw)
        if not locus or locus.group(1) != "P" or lang != language:
            continue
        text = re.sub(r"<[^>]*>", "", locus.group(2).strip())
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text).replace("{", "").replace("}", "")
        words = [w for w in re.split(r"[.,]", text) if w and "?" not in w]
        if words:
            lines.append([tuple(GROUP.findall(w)) for w in words])
    return lines


def pour(stream, template):
    words = iter(stream)
    return [[next(words) for _ in line] for line in template]


def one_edit_share(types):
    masked = collections.defaultdict(set)
    for t in types:
        for i in range(len(t)):
            masked[(i, t[:i] + t[i + 1:])].add(t)
    have = set()
    for group in masked.values():
        if len(group) > 1:
            have |= group
    for t in types:
        for i in range(len(t)):
            shorter = t[:i] + t[i + 1:]
            if shorter in types:
                have.update((t, shorter))
    return len(have) / len(types)


def mi(pairs):
    n = len(pairs)
    joint = collections.Counter(pairs)
    left = collections.Counter(a for a, _ in pairs)
    right = collections.Counter(b for _, b in pairs)
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in sorted(joint.items()))


def traits(lines):
    tokens = [w for line in lines for w in line]
    types = set(tokens[:10000])
    lengths = [len(w) for w in tokens]
    mean = sum(lengths) / len(lengths)
    cv = math.sqrt(sum((x - mean) ** 2 for x in lengths) / len(lengths)) / mean
    final = collections.Counter(w[-1] for w in tokens)
    every = collections.Counter(s for w in tokens for s in w)
    lock = sum(c * c / every[s] for s, c in sorted(final.items())) / len(tokens)
    pairs = [(a[-1], b[0]) for line in lines for a, b in zip(line, line[1:])]
    first, second = [a for a, _ in pairs], [b for _, b in pairs]
    rng, total = random.Random(450), 0.0
    for _ in range(200):
        rng.shuffle(second)
        total += mi(list(zip(first, second)))
    return [("lines", len(lines)), ("tokens", len(tokens)), ("types10k", len(types)),
            ("oneedit", one_edit_share(types)), ("cv", cv), ("lock", lock),
            ("lastshare", max(final.values()) / len(tokens)), ("edge", mi(pairs) - total / 200)]


def main():
    for name, value in table_facts():
        print("table", name, value, sep="\t")
    layouts = {x: voynich(x) for x in "AB"}
    for x, lines in layouts.items():
        for trait, value in traits(lines):
            print(x, "Voynich." + trait, value, sep="\t")
    for name, words in streams().items():
        print("stream", name + ".distinct", len(set(words)), sep="\t")
        for x, template in layouts.items():
            for trait, value in traits(pour(words, template)):
                print(x, name + "." + trait, value, sep="\t")


if __name__ == "__main__":
    main()
