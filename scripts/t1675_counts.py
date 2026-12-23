"""Counts only, after the failed forecast: cells per pair before and after the drop of shared words.

Usage: t1675_counts.py DL [--out DIR]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1675  # noqa: E402
import t1663  # noqa: E402


def largest_v(pages, design_index):
    """pair -> the largest V of any page, cells below the bar included."""
    keep, t1663.MIN_V = t1663.MIN_V, 0
    design = t1675.design_from(pages, t1675.stream_of(pages, design_index))
    t1663.MIN_V = keep
    return {p: max((c["V"] for c in design["cells"] if c["pair"] == p), default=0) for p in t1675.PAIRS}, design


def summary(pages, index):
    largest, design = largest_v(pages, index)
    have = {}
    for c in design["cells"]:
        if c["V"] >= t1663.MIN_V:
            have.setdefault(c["page"], set()).add(c["pair"])
    return {"largest_page_V": largest,
            "pages_with_a_score": {p: sum(p in s for s in have.values()) for p in t1675.PAIRS},
            "pages_with_two_pairs": {f"{a} {b}": sum(a in s and b in s for s in have.values())
                                     for a, b in t1675.COUPLES},
            "pages_with_three": sum(len(s) == 3 for s in have.values())}


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1675"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    record = {}
    for name in ("IT2a", "ZL3b"):
        pages = t1663.read_pages(args[0], name)
        full = t1663.twin_index()
        record[name] = {"shared_words_dropped": summary(pages, t1675.split_index(full)[0]),
                        "shared_words_kept": summary(pages, full)}
    t1663.dump(out, "counts.json", record)
    print(json.dumps(record, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
