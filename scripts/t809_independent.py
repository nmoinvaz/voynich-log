"""Cross-check adjacency with runs of valid slots and absolute source indices."""
import csv
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
import re
import sys


def require(test, why):
    if not test:
        raise ValueError(why)


def readable(word):
    return word.isascii() and word.isalpha() and word.islower()


def windows(mask, size):
    return sum(max(0, len(list(group)) - size + 1) for good, group in groupby(mask) if good)


def phrase_counts(slots, size):
    valid = [readable(w) for w in slots]
    common = windows(valid, size)
    emitted = max(0, sum(valid) - size + 1)
    native = max(0, len(slots) - size + 1)
    blocked = windows([ok for ok, word in zip(valid, slots) if ok or "?" in word], size)
    return Counter(emitted=emitted, native=native, false=emitted-common, lost=native-common,
                   lost_kept=0, question_blocked=emitted-blocked)


def edges(lines, keep, mutate=False):
    result = defaultdict(set)
    prior = None
    for page, head, end, seq, cuts in lines:
        ids = [j for j in seq if j in keep]
        if not ids:
            continue
        if prior and not head and page == prior[0]:
            result["break"].add((prior[1], ids[0]))
        prior = None if end else (page, ids[-1])
        pairs = list(zip(ids, ids[1:]))
        gaps = {i for i, (a, b) in enumerate(pairs) if any(a < c <= b for c in cuts)}
        if mutate:
            gaps.clear()
        for i, edge in enumerate(pairs):
            result["gap" if i in gaps else "space"].add(edge)
            if 2 <= i <= len(ids)-3 and not ({i-1, i, i+1} & gaps):
                result["T806"].add(edge)
    return result


def check(mutate):
    lines = [(0, True, False, list(range(7)), [3]), (0, False, False, [7], []),
             (0, False, True, [8, 9], [])]
    observed = edges(lines, {0, 1, 2, 4, 5, 6, 8, 9}, mutate)
    require(observed["break"] == {(6, 8)}, "empty line")
    require(observed["gap"] == {(2, 4)} and not observed["T806"], "gap carried across omission")
    counts = phrase_counts(["a", "a", "?", "a", "a", "@123;", "b"], 3)
    require(counts == Counter(emitted=3, native=5, false=3, lost=5, lost_kept=0, question_blocked=2),
            "runs across consecutive repeats")


def load(path):
    meta = {}
    words = []
    lines, phrases = defaultdict(list), defaultdict(list)
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("<"):
            continue
        loc, _, rest = line[1:].partition(">")
        if "." not in loc:
            meta[loc] = dict(re.findall(r"\$(\w)=(\w+)", rest))
            continue
        page, _, sub = loc.partition(".")
        if not re.fullmatch(r"\d+,[@+*=~&]?P\w?", sub):
            continue
        lang = meta.get(page, {}).get("L")
        if lang not in ("A", "B"):
            continue
        text = re.sub(r"\[([^\]]*)\]", lambda m: m[1].partition(":")[0], rest.strip())
        body = re.sub(r"<[^>]*>", "", text.replace("<->", ".|.")).replace("{", "").replace("}", "")
        pieces = [w for w in re.split("[,.]", body) if w]
        if re.fullmatch(r"f[0-9a-z]+", page) and meta[page].get("Q") != "T":
            phrases[lang, page].append([w for w in pieces if w != "|"])
        if not re.fullmatch(r"f\d+[rv]\d?", page):
            continue
        seq, cuts = [], []
        for w in pieces:
            if w == "|":
                cuts.append(len(words))
            else:
                seq.append(len(words))
                words.append(w)
        lines[lang].append((page, "<%>" in text or "@" in sub, "<$>" in text, seq, cuts))
    return lines, phrases, words


def rows(path):
    lines, phrases, words = load(path)
    keep = {i for i, w in enumerate(words) if readable(w)}
    for lang in "AB":
        native = edges(lines[lang], range(len(words)))
        emitted = edges(lines[lang], keep)
        for unit in ("space", "gap", "break", "T806"):
            extra = emitted[unit] - native[unit]
            lost = native[unit] - emitted[unit]
            require(all(b > a+1 for a, b in extra), "adjacent endpoints newly eligible")
            kept = sum(a in keep and b in keep for a, b in lost)
            blocked = sum(any("?" in w for w in words[a+1:b]) for a, b in extra)
            yield lang, unit, len(emitted[unit]), len(native[unit]), len(extra), len(lost), kept, blocked
        for size, name in ((2, "T790-pairs"), (3, "T790-triples")):
            total = Counter()
            for (lg, page), page_rows in phrases.items():
                if lg == lang and sum(readable(w) for seq in page_rows for w in seq) >= 40:
                    for seq in page_rows:
                        total.update(phrase_counts(seq, size))
            yield lang, name, *(total[field] for field in FIELDS)


FIELDS = "emitted native false lost lost_kept question_blocked".split()
if __name__ == "__main__":
    check("--mutate=gap" in sys.argv)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["reading", "language", "unit", *FIELDS])
    for name in ("ZL3b", "IT2a"):
        for row in rows(Path(sys.argv[1]) / "voynich_20261028/data" / (name+"-n.txt")):
            writer.writerow([name, *row])
