"""T1819: T1805's plants and nulls with a search that reaches higher tables (results/t1819/plan.md).
Usage: python3.14 -B -s scripts/t1819_search.py clean|arms REPO OUT
Trials already in OUT are kept and skipped."""
import csv
import random
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1805_align as A  # noqa: E402

BASE = A.Aligner
from t1813_search import MAX_ROUNDS, PARAMS, starts  # noqa: E402  (replaces A.Aligner on import)

DIAGONAL_SPANS, KEPT, KICKS, MAX_SHIFT = (1.0, .9, .75, .6, .5), 8, 40, 30
TRUE_BOOK = []  # best score after each phase, for the true book's search of the current trial


class Reached(Exception):
    pass


class Searcher(BASE):
    """The first search is the true book's; later ones, the nulls, stop once they reach its score."""
    target = None

    def best(self, order):
        self.order, self.top, self.seen = order, None, set()
        phases = []
        try:
            for phase in (self.diagonals, self.old_starts, self.kicks):
                phase()
                phases.append(self.top[0])
        except Reached:
            return self.top
        if self.target is None:
            self.target = self.top[0]
            TRUE_BOOK[:] = phases
        return self.top

    def climb(self, pairs):
        for _ in range(MAX_ROUNDS):
            state = tuple(pairs)
            if state in self.seen:
                return
            self.seen.add(state)
            score, pairs = self.match(self.order, self.vectors(self.order, pairs))
            if self.top is None or score > self.top[0]:
                self.top = score, pairs
                if self.target is not None and score >= self.target:
                    raise Reached

    def diagonals(self):
        n, J = len(self.order), len(self.keys)
        for span in DIAGONAL_SPANS:
            K = round(span * n)
            ranked = []
            for s in range(max(J - K, 0) + 1):
                pairs = [(int(m * n / K), s + m) for m in range(min(K, J))]
                h = self.vectors(self.order, pairs)
                own = sum(self.rows[self.order[i]][j] + h[self.initials[self.order[i]]][j] for i, j in pairs)
                ranked.append((-own, s, pairs))
            for _, _, pairs in sorted(ranked)[:KEPT]:
                self.climb(pairs)

    def old_starts(self):
        for pairs in starts(len(self.order), len(self.keys)):
            self.climb(pairs)

    def kicks(self):
        J = len(self.keys)
        rng = random.Random(f"1819:kick:{len(self.order)}:{J}")
        for _ in range(KICKS):
            pairs = sorted(self.top[1])
            if not pairs:
                return
            most = max(len(pairs) // 2, 1)
            L = rng.randint(min(5, most), most)
            a = rng.randrange(len(pairs) - L + 1)
            d = rng.choice((-1, 1)) * rng.randint(1, MAX_SHIFT)
            moved = [(i, j + d) for i, j in pairs[a:a + L] if 0 <= j + d < J]
            if not moved:
                continue
            self.climb([p for p in pairs[:a] if p[1] < moved[0][1]] + moved
                       + [p for p in pairs[a + L:] if p[1] > moved[-1][1]])


A.Aligner = Searcher


def trial(job):
    return A.trial(job) + tuple(f"{s:.6f}" for s in TRUE_BOOK)


def written(path, header):
    """The rows an interrupted run left, typed as trial() returns them."""
    if not path.exists() or not path.stat().st_size:
        return []
    assert path.read_bytes().endswith(b"\n")
    with open(path, newline="", encoding="utf-8") as f:
        head, *lines = csv.reader(f)
    assert tuple(head) == header
    return [(r[0], r[1], int(r[2]), r[3], int(r[4]), int(r[5]), r[6], *map(int, r[7:11]), *r[11:]) for r in lines]


def main(mode, repo, out):
    arms = A.ARMS[:1] if mode == "clean" else A.ARMS[1:]
    jobs = [(PARAMS, name, a, s) for a in arms for name in A.BOOKS for s in A.SEEDS]
    header = ("book", "arm", "seed", "score", "nulls", "nulls_above", "p", "found_01", "found_05", "entries_right",
              "entries_present", "after_diagonals", "after_old_starts", "after_block_shifts")
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{mode}_trials.csv"
    rows = written(path, header)
    assert [(r[0], r[1], r[2]) for r in rows] == [(name, a["name"], s) for _, name, a, s in jobs[:len(rows)]]
    with Pool(2, initializer=A.init, initargs=(repo,)) as pool, \
            open(path, "a" if rows else "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        if not rows:
            w.writerow(header)
        for row in pool.imap(trial, jobs[len(rows):], chunksize=1):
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
