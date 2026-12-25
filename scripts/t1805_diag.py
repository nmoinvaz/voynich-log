"""Post hoc, not in the plan: why the positive control fails. For each clean plant, the score the search reaches
against the score with the head table counted from the true pairs, and what that table's alignment recovers.
Usage: python3.14 -B -s scripts/t1805_diag.py REPO"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1805_align as A  # noqa: E402


def main(repo):
    A.init(repo)
    with open(A.OUT / "dev.csv") as f:
        top = max(csv.DictReader(f), key=lambda r: float(r["mean_z"]))
    params = (float(top["r"]), int(top["a"]), float(top["b"]))
    rows = []
    for name in A.BOOKS:
        entries = A.book(name)
        order = list(range(len(entries)))
        for seed in A.SEEDS:
            section, truth = A.plant(A.SECTION, A.NAIBBE, entries, A.ARMS[0], f"clean:{name}:{seed}")
            al = A.Aligner(entries, section, params)
            score, pairs = al.best(order)
            told_score, told = al.match(order, al.vectors(order, [(i, j) for j, i in truth.items()]))
            right = lambda p: sum(truth.get(j) == i for i, j in p)
            rows.append((name, seed, f"{score:.3f}", f"{told_score:.3f}", right(pairs), right(told), len(truth)))
    A.write(A.OUT / "diag_clean.csv",
            ("book", "seed", "search_score", "told_score", "search_right", "told_right", "entries"), rows)
    for name in A.BOOKS:
        r = [x for x in rows if x[0] == name]
        print(name, "told score above search in", sum(float(x[3]) > float(x[2]) for x in r), "of", len(r),
              "; right: search", sum(x[4] for x in r), "told", sum(x[5] for x in r), "of", sum(x[6] for x in r))


if __name__ == "__main__":
    main(Path(sys.argv[1]).expanduser())
