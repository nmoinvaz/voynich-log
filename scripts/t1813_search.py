"""T1813: T1805's plants and nulls with a harder search (results/t1813/plan.md).
Usage: python3.14 -B -s scripts/t1813_search.py clean|arms REPO OUT"""
import csv
import itertools
import random
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1805_align as A  # noqa: E402

PARAMS = (.5, 20, 0.0)
OFFSETS = [i / 10 for i in range(11)]
RANDOM_STARTS, MAX_ROUNDS = 31, 100


def starts(n, J):
    for span, offset in itertools.product(A.SPANS, OFFSETS):
        K = round(span * n)
        s = round(offset * max(J - K, 0))
        yield [(int(m * n / K), s + m) for m in range(min(K, J))]
    rng = random.Random(f"1813:start:{n}:{J}")
    for _ in range(RANDOM_STARTS):
        K = rng.randint(n // 2, min(n, J))
        yield list(zip(sorted(rng.sample(range(n), K)), sorted(rng.sample(range(J), K))))


class Searcher(A.Aligner):
    """The first search is the true book's; later ones, the nulls, stop once they reach its score."""
    target = None

    def best(self, order):
        top, seen = None, set()
        for pairs in starts(len(order), len(self.keys)):
            for _ in range(MAX_ROUNDS):
                state = tuple(pairs)
                if state in seen:
                    break
                seen.add(state)
                score, pairs = self.match(order, self.vectors(order, pairs))
                if top is None or score > top[0]:
                    top = score, pairs
                    if self.target is not None and score >= self.target:
                        return top
        if self.target is None:
            self.target = top[0]
        return top


A.Aligner = Searcher


def main(mode, repo, out):
    arms = A.ARMS[:1] if mode == "clean" else A.ARMS[1:]
    jobs = [(PARAMS, name, a, s) for a in arms for name in A.BOOKS for s in A.SEEDS]
    header = ("book", "arm", "seed", "score", "nulls", "nulls_above", "p", "found_01", "found_05", "entries_right",
              "entries_present")
    rows = []
    out.mkdir(parents=True, exist_ok=True)
    with Pool(2, initializer=A.init, initargs=(repo,)) as pool, \
            open(out / f"{mode}_trials.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        for row in pool.imap(A.trial, jobs, chunksize=1):
            rows.append(row)
            w.writerow(row)
            f.flush()
            print(len(rows), "of", len(jobs), *row, flush=True)
    summary = []
    for i in range(0, len(rows), len(A.SEEDS)):
        r = rows[i:i + len(A.SEEDS)]
        present = sum(x[10] for x in r)
        summary.append((r[0][0], r[0][1], len(r), sum(x[7] for x in r), sum(x[8] for x in r),
                        f"{sum(x[9] for x in r) / present:.4f}" if present else ""))
    A.write(out / f"{mode}_summary.csv",
            ("book", "arm", "seeds", "found_01", "found_05", "share_entries_right"), summary)


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]).expanduser(), Path(sys.argv[3]).expanduser())
