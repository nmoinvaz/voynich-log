"""Audit the observed contrasts from the frozen lists of matched folios."""
import csv
from collections import Counter
from math import fsum, isclose, sqrt
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t442_ivtff as iv


def rows(folder, name):
    with (folder / name).open() as f:
        return list(csv.DictReader(f))


def audit(dl, folder, out):
    details, totals = [], []
    for score in rows(folder, "score.csv"):
        edition = score["edition"]
        _, lines = iv.read(dl / (edition + "-n.txt"))
        leaves = {r["folio"]: r for r in rows(folder, "leaves.csv")
                  if r["edition"] == edition and not r["exclusion"]}
        bags = {f: Counter() for f in leaves}
        for line in lines:
            folio = re.match(r"f(\d+)", line["page"])[1]
            if folio in bags and line["ltype"][0] == "P":
                for units in line["toks"]:
                    token = "".join(units)
                    if token.isascii() and token.isalpha() and token.islower():
                        bags[folio][token] += 1
        for folio, counts in bags.items():
            if sum(counts.values()) != int(leaves[folio]["tokens"]):
                raise ValueError(f"token count for {folio}")

        def normalized(counts):
            norm = sqrt(sum(x*x for x in counts.values()))
            return {key: value/norm for key, value in counts.items()}

        vectors = {f: normalized(bag) for f, bag in bags.items()}

        def similarity(pair):
            a, b = (vectors[x] for x in pair.split("-"))
            return fsum(a[w]*b[w] for w in a.keys() & b.keys())

        diffs, ceilings = [], []
        for r in rows(folder, "pairs.csv"):
            if r["edition"] != edition or not int(r["matched"]):
                continue
            pool = list(map(similarity, r["controls"].split()))
            mean = fsum(pool)/len(pool)
            for pair in r["targets"].split():
                obs = similarity(pair)
                diffs.append(obs-mean)
                ceilings.append(max(pool)-mean)
                details.append((edition, r["Q"], r["distance"], pair, obs, mean,
                                max(pool), obs-mean))
        d = fsum(diffs)/len(diffs)
        if not isclose(d, float(score["D"]), rel_tol=0, abs_tol=1e-14):
            raise ValueError("contrast mismatch")
        totals.append((edition, len(diffs), sum(x > 0 for x in diffs), d,
                       fsum(ceilings)/len(ceilings)))
    for name, header, data in [
        ("contrasts", "edition Q distance pair cosine pool_mean pool_max difference", details),
        ("audit", "edition matched positive D max_pseudo_D", totals),
    ]:
        with (out / (name + ".csv")).open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(header.split())
            writer.writerows(data)


if __name__ == "__main__":
    audit(*map(Path, sys.argv[1:]))
