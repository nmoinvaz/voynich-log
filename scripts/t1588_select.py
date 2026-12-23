"""T1588 step 4 and 7: pick the manuscript loader and the Latin cut from published values only."""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1588_load as L

WANT = {
    "ZL3b": dict(pairs=225, within=208, joins=17, exact=5, one_edit=25, F=25, R=18, joinF=0, joinR=1),
    "IT2a": dict(pairs=224, within=207, joins=17, F=24, R=18, joinF=0, joinR=0),
}


def manuscript(out):
    listed = L.listed_joins()
    rows = []
    for reading, want in WANT.items():
        raw = L.raw_pages(reading)
        for fros, opt in [(f, o) for f in ("keep", "skip") for o in L.OPTIONS]:
            pages = L.pages_of(raw, opt, fros)
            got = L.reader_values(pages)
            misses = L.join_misses(pages, listed) if reading == "ZL3b" else []
            off = [k for k in want if got[k] != want[k]]
            rows.append([reading, fros, *opt, *[got[k] for k in got], len(misses), " ".join(off)])
    with open(out / "loader.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "fros", "braces", "gap", "comma", "odd", *got, "join_word_misses", "values_off"])
        w.writerows(rows)
    print(f"joins listed in t294.md: {len(listed)}")
    for row in rows:
        print(*row)


def latin(out):
    rows = []
    for accents in ("strip", "plain", "keep"):
        books = L.latin_books(accents)
        names = list(books)
        if accents == "strip":
            print("books", len(names), "words", sum(map(len, books.values())))
        for how in ("book", "stream"):
            if how == "book":
                per = [L.turns(L.cut(books[b])) for b in names]
                for n in range(1, len(names) + 1):
                    pool = [t for turns in per[:n] for t in turns]
                    if len(pool) >= 477:
                        rows.append(latin_row(accents, how, n, pool))
                        break
            else:
                words = [(w, b) for b in names for w in books[b]]
                pages = L.cut(words)
                pool = []
                for i, (p, q) in enumerate(zip(pages, pages[1:])):
                    if p[-1][1] == q[0][1]:
                        pool += L.turns([[w for w, _ in p], [w for w, _ in q]])
                    if len(pool) == 477:
                        rows.append(latin_row(accents, how, i + 2, pool))
                        break
    with open(out / "latin_cut.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["accents", "cut", "books_or_pages", "pairs", "F", "R"])
        w.writerows(rows)
    for row in rows:
        print(*row)


def latin_row(accents, how, n, pool):
    return [accents, how, n, *counts(pool)]


def counts(pool):
    return [len(pool), sum(L.match(t[0], t[1]) for t in pool), sum(L.match(t[2], t[3]) for t in pool)]


if __name__ == "__main__":
    out = L.ROOT / "results/t1588"
    manuscript(out)
    latin(out)
    print("timm pairs, F, R", *counts(L.timm_pool()))
