"""Exploratory, after the results: other nulls and filters for F321's scratch numbers.
Usage: t1380_explore.py OUT"""
import json, random, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1380_recount import CELLS, INLINE, mi, mean, zscore  # noqa: E402
from t1380_reviewed import BASE, Text, paragraphs, rows  # noqa: E402


def within_paragraph(text, paras, language):
    spans, base = [], 0
    for _, p in paras:
        spans.append((base, base + len(p)))
        base += len(p)
    lines = text.lines

    def stats(order):
        w = [text.words[i] for i in order]
        rest = [lines[i] for i in order]
        pairs = [(i, j) for i, j in text.lag[1] if text.differs(w[i], w[j])]
        second = lambda i: rest[i][1][0] if len(rest[i]) > 1 else None
        features = {
            "first_to_first": lambda i: w[i][0],
            "last_of_line": lambda i: rest[i][-1][-1],
            "last_of_first_word": lambda i: w[i][-1],
            "second_word": second,
        }
        out = {k: mi([(a, w[j][0]) for i, j in pairs if (a := f(i)) is not None]) for k, f in features.items()}
        out["to_second_word"] = mi([(w[i][0], b) for i, j in pairs if (b := second(j))])
        cells = Counter((w[i][0], w[j][0]) for i, j in pairs)
        return out, [cells[c] for c in CELLS[language]], pairs

    obs, counts, pairs = stats(list(range(len(text.words))))
    rng, null = random.Random(9), []
    for _ in range(500):
        order = []
        for a, b in spans:
            order += rng.sample(range(a, b), b - a)
        null.append(stats(order)[:2])
    left = Counter(text.words[i][0] for i, _ in pairs)
    right = Counter(text.words[j][0] for _, j in pairs)
    return {
        "z": {k: zscore(v, [n[0][k] for n in null]) for k, v in obs.items()},
        "cells": {a + "->" + b: {"count": counts[n], "expected_shuffle": mean([x[1][n] for x in null]),
                                 "expected_independent": left[a] * right[b] / len(pairs)}
                  for n, (a, b) in enumerate(CELLS[language])},
    }


def inline_filtered(text, paras):
    pairs = [(a[0], b[0]) for _, p in paras for line in p for a, b in zip(line, line[1:]) if text.differs(a, b)]
    left, right, joint = Counter(a for a, _ in pairs), Counter(b for _, b in pairs), Counter(pairs)
    return {a + "->" + b: joint[a, b] * len(pairs) / (left[a] * right[b]) for a, b in INLINE}


def main():
    result = {}
    for language in "AB":
        paras = paragraphs(rows(BASE), language, BASE)
        text = Text(paras, BASE)
        result[language] = within_paragraph(text, paras, language)
        result[language]["inline_filtered"] = inline_filtered(text, paras)
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
