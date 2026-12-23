"""Exploratory: effect of each unstated convention, and the planted control's real replacement share."""
import argparse
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1519_checks as c  # noqa: E402
from t1519_recount import chunk, test  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timm")
    ap.add_argument("--dl", default=os.path.expanduser("~/Source/voynich-log/dl"))
    args = ap.parse_args()
    base = c.texts(args, "keep")
    letters = {k: [[[tuple("".join(w)) for w in l] for l in p] for p in v] for k, v in base.items()}
    own = [[c.glyphs(w) for w in l.split()] for l in open(args.timm, encoding="utf-8")
           if not l.startswith("#")]
    cases = [(f"{k}, edits counted in EVA letters", letters[k]) for k in ("A", "B", "Timm")]
    cases += [(f"Timm, own lines, {n} a page", chunk([l for l in own if l], n)) for n in (20, 29)]
    print("case,words,match_pct,ratio")
    for name, pages in cases:
        r = test(pages, 50, 1519)
        print(f'"{name}",{r["words"]},{100 * r["obs"]:.2f},{r["ratio"]:.4f}')
    planted = c.plant(base["Latin"], random.Random(1519))
    changed = total = 0
    for old, new in zip(base["Latin"], planted):
        for a, b in zip(old[1:], new[1:]):
            changed += sum(x != y for x, y in zip(a, b))
            total += len(a)
    print(f"planted control: {100 * changed / total:.2f}% of words on lines 2+ differ from the source")


if __name__ == "__main__":
    main()
