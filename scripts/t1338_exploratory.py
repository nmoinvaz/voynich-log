"""Exploratory, written after the results were seen; none of it decides the verdict.

Usage: t1338_exploratory.py OUT.txt"""
import importlib.util
import random
import sys
from collections import Counter
from pathlib import Path

spec = importlib.util.spec_from_file_location("recount", Path(__file__).with_name("t1338_recount.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


def main():
    out = []
    paras = R.parse()["A"]
    rel, words, _ = R.relations(paras)
    unit = range(len(words))
    out.append("A cells near |z| = 4: ten seeds of 200 shuffles")
    for name, fa, fb, a, b in (("h1", "L", "F", "n", "o"), ("h1", "L", "F", "l", "q"), ("ss", "F", "F", "q", "ch")):
        first, second, keys = rel[name]
        zs, calls = [], 0
        obs = sum(words[i][fa] == a and words[j][fb] == b for i, j in zip(first, second))
        for seed in range(10):
            values = [sum(words[i][fa] == a and words[j][fb] == b for i, j in zip(first, perm))
                      for perm in R.shuffles(first, second, keys, random.Random(seed), unit)]
            z = R.zscore(obs, values)
            zs.append(z)
            calls += abs(z) >= 4 and (obs > max(values) or obs < min(values))
        out.append(f"  {a}->{b}: z {min(zs):.2f} to {max(zs):.2f}, mean {sum(zs) / 10:.2f}, odd in {calls}/10")

    for lang, paras in R.parse().items():
        rel, words, _ = R.relations(paras)
        first, second, keys = rel["h1"]
        size = len(rel["es"][0])
        rng = random.Random(f"{lang}-explore")
        nulls = {"line-break strata (paragraph, partner in last line)": lambda i: (keys[i][0], keys[i][1] == len(paras[keys[i][0]]) - 1),
                 "whole paragraph": lambda i: keys[i][0],
                 "no strata": lambda i: 0}
        for label, key in nulls.items():
            zs = []
            for _ in range(10):
                take = rng.sample(range(len(first)), size)
                a = [words[first[i]]["L"] for i in take]
                b = [words[second[i]]["F"] for i in take]
                groups = {}
                for at, i in enumerate(take):
                    groups.setdefault(key(i), []).append(at)
                null = []
                for _ in range(R.DRAWS):
                    perm = list(b)
                    for g in groups.values():
                        v = [b[x] for x in g]
                        rng.shuffle(v)
                        for x, y in zip(g, v):
                            perm[x] = y
                    null.append(R.mi(Counter(zip(a, perm)), size))
                zs.append(R.zscore(R.mi(Counter(zip(a, b)), size), null))
            out.append(f"{lang} subsample range, null {label}: {min(zs):.1f} to {max(zs):.1f}")
    text = "\n".join(out) + "\n"
    Path(sys.argv[1]).write_text(text)
    print(text, end="")


main()
