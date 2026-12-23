"""Exploratory: exact matched intervals when the fRos page header is read, so that its labels are matched by $I and $L, with two-glyph and two-letter minimums.
Usage: t1506_fros.py DL"""
import collections
import re
import sys

import t1506_reviewed as reviewed
from t1506_exact import exact
from t1506_recount import FILES, JOINS
from t1506_reviewed import CLOSE, load, words


def main(dl):
    for minimum, pattern in (("glyphs", reviewed.GLYPH), ("letters", re.compile("[a-z]"))):
        reviewed.GLYPH = pattern
        count(dl, minimum)


def count(dl, minimum):
    for reading, name in FILES.items():
        pages, loci = load(f"{dl}/{name}")
        fros = dict(pages)
        for line in open(f"{dl}/{name}", encoding="utf-8"):
            head = re.match(r"<(fRos)>\s*<!(.*)>", line)
            if head:
                fros[head[1]] = dict(re.findall(r"\$(\w)=(\w+)", head[2]))
        for join_name, kinds in JOINS.items():
            found = words(loci, kinds, True)[0]
            labels = [(p, g) for p, t, g in found if t == "L"]
            text = [(p, g) for p, t, g in found if t in "PRC"]
            share = sum(g[-1] in CLOSE for _, g in labels) / len(labels)
            for tag, heads in (("as run", pages), ("fRos read", fros)):
                by = {k: collections.defaultdict(list) for k in "IL"}
                for page, g in text:
                    for k in "IL":
                        by[k][heads.get(page, {}).get(k)].append(g[-1] in CLOSE)
                probs, ros = [], []
                for page, _ in labels:
                    head = heads.get(page, {})
                    pool = by["I"].get(head.get("I"), [])
                    if len(pool) < 300:
                        pool = by["L"].get(head.get("L")) or [g[-1] in CLOSE for _, g in text]
                    probs.append(sum(pool) / len(pool))
                    if page == "fRos":
                        ros.append((len(pool), probs[-1]))
                lo, hi = exact(probs, .005), exact(probs, .995)
                print(f"{minimum:7} {reading} {join_name:8} {tag:9} fRos labels {len(ros)} pool {ros[0][0]} closing {ros[0][1]:.3f} "
                      f"share {share:.4f} exact {lo:.4f}-{hi:.4f} mean {sum(probs) / len(probs):.4f} "
                      f"{'replicates' if lo <= share <= hi else 'contradicts'}")


main(*sys.argv[1:])
