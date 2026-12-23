"""First-pass recount of T355, built from results/t1324/plan.md."""

import hashlib
import json
import math
import random
import re
import sys
from collections import Counter
from operator import eq
from pathlib import Path

EDITIONS = ("ZL3b", "IT2a")
OFFSETS = (-2, -1, 0, 1, 2)
DATA = Path.home() / "Source/voynich-log/dl/ivtff"
LOCUS = re.compile(r"<(f[^.<>,]+)\.[^,<>]+,([@+*=&~/!])([A-Z])[^>]*>\s+(.*)")


def paragraph_lines(path):
    paragraph = 0
    previous = None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        found = LOCUS.match(raw)
        if not found:
            continue
        page, _, kind, text = found.groups()
        if kind != "P":
            previous = None
            continue
        if "<%>" in text or previous != page:
            paragraph += 1
        previous = None if "<$>" in text else page
        gap = "<->" in text or "<~>" in text
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^\]:]*)(?::[^\]]*)*\]", r"\1", text)
        text = re.sub(r"@\d+;", "?", text)
        text = text.replace("{", "").replace("}", "")
        words = [w for w in re.split(r"[.,]", text.strip().lower()) if w]
        yield page, paragraph, gap, words


def readable(word):
    return re.fullmatch("[a-z]+", word) is not None


def starts(words):
    out, at = [], 0
    for word in words:
        out.append(at)
        at += len(word) + 1
    return out


def pairs(path):
    """Per offset, a list of (page, fifth, upper word, lower word)."""
    out = {d: [] for d in OFFSETS}
    upper = None
    for line in paragraph_lines(path):
        page, paragraph, gap, words = line
        if upper and upper[:2] == (page, paragraph) and not upper[2] and not gap and upper[3]:
            above = upper[3]
            above_starts = starts(above)
            end = above_starts[-1] + len(above[-1])
            for i, at in enumerate(starts(words)):
                if i == 0 or at >= end:
                    continue
                straight = max(j for j, s in enumerate(above_starts) if s <= at)
                for d in OFFSETS:
                    j = straight + d
                    if 0 <= j < len(above) and readable(above[j]) and readable(words[i]):
                        out[d].append((page, 5 * i // len(words), above[j], words[i]))
        upper = line
    return out


def grouped(items):
    groups = {}
    for page, fifth, up, low in items:
        a, b = groups.setdefault((page, fifth), ([], []))
        a.append(up)
        b.append(low)
    return list(groups.values())


def exact_moments(groups):
    """Mean and variance of the match count when each group's lower words are permuted."""
    mean = var = 0.0
    for a, b in groups:
        n = len(a)
        rows, cols = Counter(a), Counter(b)
        total = sum(rows[k] * cols[k] for k in rows)
        mean += total / n
        if n < 2:
            continue
        # sum of squared doubly centred entries of the n by n match matrix
        squares = (total
                   - sum(rows[k] * cols[k] ** 2 for k in rows) / n
                   - sum(cols[k] * rows[k] ** 2 for k in rows) / n
                   + (total / n) ** 2)
        var += squares / (n - 1)
    return mean, var


def score(items, draws, seed):
    groups = grouped(items)
    observed = sum(sum(map(eq, a, b)) for a, b in groups)
    rng = random.Random(seed)
    work = [(a, list(b)) for a, b in groups]
    samples = []
    for _ in range(draws):
        hits = 0
        for a, b in work:
            rng.shuffle(b)
            hits += sum(map(eq, a, b))
        samples.append(hits)
    mean = sum(samples) / draws
    sd = math.sqrt(sum((s - mean) ** 2 for s in samples) / (draws - 1))
    exact_mean, exact_var = exact_moments(groups)
    return {
        "n": len(items), "observed": observed, "mean": mean, "sd": sd,
        "oe": observed / mean, "z": (observed - mean) / sd,
        "exact_oe": observed / exact_mean,
        "exact_z": (observed - exact_mean) / math.sqrt(exact_var),
    }


def split_halves(pages):
    pages = list(pages)
    random.Random(355).shuffle(pages)
    return set(pages[: len(pages) // 2]), set(pages[len(pages) // 2:])


def measure(items, draws, seed):
    halves = split_halves(dict.fromkeys(item[0] for item in items[0]))
    out = {}
    for d in OFFSETS:
        first = [(p, f, a[0], b[0]) for p, f, a, b in items[d]]
        out[str(d)] = {
            "first": score(first, draws, seed),
            "half1": score([t for t in first if t[0] in halves[0]], draws, seed + 1),
            "half2": score([t for t in first if t[0] in halves[1]], draws, seed + 2),
            "whole": score(items[d], draws, seed + 3),
        }
    return out


def main():
    target, draws = Path(sys.argv[1]), int(sys.argv[2])
    target.mkdir(parents=True, exist_ok=True)
    result = {}
    for edition in EDITIONS:
        path = DATA / f"{edition}-n.txt"
        result[edition] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                           "offsets": measure(pairs(path), draws, 1324)}
        for d, cells in result[edition]["offsets"].items():
            print(edition, d, cells["first"]["n"], " ".join(
                f"{name} {c['oe']:.3f}/{c['z']:.2f}({c['exact_z']:.2f})" for name, c in cells.items()),
                flush=True)
    (target / "counts.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
