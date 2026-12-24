"""T1752, seen after the score: H1's page z by scribe and work. Method: results/t1752/README.md.

Usage: t1752_h1.py DL OUT
"""
import math
import sys
from collections import Counter
from itertools import groupby
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1752_pool as p  # noqa: E402


def main(dl, out):
    keys, entries = p.committed(out)
    (ms, twins), = p.designs_of(dl, ["H1"], [entries[keys.index("H1")]])
    design = p.t1736.build(ms, twins)
    z = p.z_of(ms["pages"], design, design["observed"])
    contexts = {}
    for line in ms["lines"]:
        contexts.setdefault(line[0], Counter())[line[2]] += 1
    # scribe and work are numbered by first appearance, so no name is written
    numbers, pages = {}, []
    for i, page in enumerate(ms["pages"]):
        context = contexts[i].most_common(1)[0][0]
        pages.append((numbers.setdefault(context, len(numbers) + 1), page["id"].split("/")[1], z[i]))
    runs = []
    for number, group in groupby(pages, key=lambda x: x[0]):
        rows = list(group)
        values = [x[2] for x in rows]
        mean = math.fsum(values) / len(values)
        runs.append({"group": number, "from": rows[0][1], "to": rows[-1][1], "pages": len(rows),
                     "mean_z": mean, "min_z": min(values), "max_z": max(values),
                     "sd_z": math.sqrt(math.fsum((v - mean) ** 2 for v in values) / len(values))})
    p.t.dump(out, "h1.json", runs)


if __name__ == "__main__":
    main(*sys.argv[1:])
