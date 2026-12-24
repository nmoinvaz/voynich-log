"""Print the pages with twin tokens in each scribe and work group of the qualifying manuscripts.

Usage: t1736_groups.py DL
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1736  # noqa: E402

t = t1736.t


def main():
    corpus = t.t1731_load.corpus(sys.argv[1])
    for key in t.qualifying(t.t1731_load.ROOT / "results" / "t1736")[0]:
        ms = corpus[key]
        rows = {(page, stratum[:2]) for page, _, stratum, _ in
                t.stream(ms, t.twins_of(ms), pooled=True, context=True)}
        groups = Counter(context for _, context in rows)
        print(key, len(groups), "groups:",
              "; ".join(f"scribe {s} work {w}: {n} pages" for (s, w), n in sorted(groups.items())))


if __name__ == "__main__":
    main()
