"""T1713 premise: counts of twin tokens only, no page lean.

Usage: t1713_premise.py DL
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1679  # noqa: E402


def tie(square, total):
    """Rough r that shared tokens give the two z with no page lean, from pooled counts (sh and long as A)."""
    n = {(a, b): square[f"{'sh' if a else 'ch'} {'long' if b else 'short'}"] for a in (0, 1) for b in (0, 1)}
    all_ = sum(n.values())
    pa, pb = (n[1, 0] + n[1, 1]) / all_, (n[0, 1] + n[1, 1]) / all_
    plume = [n[1, b] / (n[0, b] + n[1, b]) for b in (0, 1)]
    run = [n[a, 1] / (n[a, 0] + n[a, 1]) for a in (0, 1)]
    cov = sum(count * plume[b] * run[a] for (a, b), count in n.items()) / all_ - n[1, 1] / all_
    return cov / math.sqrt(pa * (1 - pa) * pb * (1 - pb)) * all_ / math.sqrt(total["plume"] * total["run"])


def counts(dl, name):
    plume = {w: e for w, e in t1663.twin_index().items() if e[0][0] == "ch"}
    run = t1679.twin_index(t1679.twin_lists(name))
    pages = t1663.read_pages(dl, name)
    total, square = Counter(), Counter()
    per_page = []
    for _, _, lines in pages:
        n = Counter()
        for _, _, words in lines:
            for w in words[1:-1]:
                a, b = w in plume, w in run
                total["plume"] += a
                total["run"] += b
                total["both"] += a and b
                n["plume"] += a
                n["run"] += b
                n["plume only"] += a and not b
                n["run only"] += b and not a
                if a and b:
                    square[("ch" if plume[w][0][2] else "sh") + " " + ("long" if run[w][0][2] else "short")] += 1
        per_page.append(n)
    return {"tokens": dict(total), "shared_tokens_by_form": dict(sorted(square.items())),
            "word_tie_r_estimate": tie(square, total),
            "pages_with_10_in_both": sum(n["plume"] >= 10 and n["run"] >= 10 for n in per_page),
            "pages_with_10_in_both_without_shared":
                sum(n["plume only"] >= 10 and n["run only"] >= 10 for n in per_page)}


def main():
    dl, = sys.argv[1:]
    print(json.dumps({name: counts(dl, name) for name in ("IT2a", "GC2a")}, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
