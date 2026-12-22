"""Recount mobile strata without tabulating observed marks by page."""
from collections import Counter
import csv
from itertools import groupby
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t851_gate import OUT, prior, require


def verify(repo):
    h = prior.headers(repo)
    records = []
    for page, tokens in prior.raw_lines(repo / "voynich_20261028/data/ZL3b-n.txt").values():
        meta = h.get(page, {})
        for _, word, flag in tokens:
            if word:
                records.append(((word, meta.get("H","?"), meta.get("I","?")), page, flag))
    totals = Counter()
    for _, rows in groupby(sorted(records), key=lambda x:x[0]):
        _, pages, flags = zip(*rows)
        status = ("single_page" if min(pages)==max(pages) else
                  "mobile" if min(flags)!=max(flags) else "constant")
        totals[status,"strata"] += 1
        totals[status,"tokens"] += len(pages)
        totals[status,"marks"] += sum(flags)
    with (OUT / "coverage.csv").open() as f:
        for row in csv.DictReader(f):
            for unit in ("strata", "tokens", "marks"):
                require(totals[row["status"], unit] == int(row[unit]), "coverage")
    require(totals["mobile","marks"] < 2, "pair possible")
    with (OUT / "trials.csv").open() as f:
        trials = list(csv.DictReader(f))
        require(len(trials)==200 and all(int(r["pairs"])==0 and float(r["p"])==1
                                        for r in trials), "control outcomes")
    print(len(records), "tokens checked, fewer than two mobile marks")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
