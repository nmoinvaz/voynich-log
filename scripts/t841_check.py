"""Recount edges from explicit starts and ends and check the saved permutation tails."""
from collections import defaultdict
import csv
from fractions import Fraction
from itertools import combinations, pairwise
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t832_gate import gc, glyphs, require

OUT = Path(__file__).resolve().parents[1] / "results/t841"


def rows(stem):
    with (OUT / (stem + ".csv")).open() as f:
        return list(csv.DictReader(f))


def ordered(base, name, languages):
    result = []
    current = []

    def flush():
        inside = current[1:-1]
        if len(inside) >= 4 and all(v for _, v in inside):
            result.append((languages[page], page, current[0][0], current[-1][0],
                           [v for _, v in inside]))
        current.clear()

    page = None
    for r in gc.iv.read(base / (name + "-n.txt"))[1]:
        if not r["ltype"].startswith("P"):
            continue
        if page != r["page"] or "<%>" in r["raw"]:
            flush()
        page = r["page"]
        if languages.get(page) in ("A", "B"):
            current.append((r["num"], len(glyphs(r["toks"], None))))
        if r["pend"]:
            flush()
    flush()
    return result


def verify(repo, dl):
    gc.shares.old.vx.setup(repo, dl)
    base = repo / "voynich_20261028/data"
    languages = {k:h.get("L") for k, h in gc.iv.read(base / "ZL3b-n.txt")[0].items()}
    draws = defaultdict(list)
    for r in rows("draws"):
        require(int(r["A"]) + int(r["B"]) == int(r["pooled"]), "draw sum")
        draws[r["reading"]].append(r)
    for name in ("ZL3b", "IT2a"):
        items = ordered(base, name, languages)
        saved = [(r["section"], r["page"], int(r["first"]), int(r["last"]),
                  list(map(int, r["interiors"].split()))) for r in rows("paragraphs")
                 if r["reading"] == name]
        require(items == saved, "ordered paragraphs")
        for row in rows("score"):
            if row["reading"] != name:
                continue
            scope = row["scope"]
            parts = [p[-1] for p in items if scope in (p[0], "pooled")]
            edges = [abs(a-b) for v in parts for a, b in pairwise(v)]
            expected = sum(Fraction(2*sum(abs(a-b) for a, b in combinations(v, 2)), len(v))
                           for v in parts) / len(edges)
            require((sum(edges), len(edges)) == (int(row["sum"]), int(row["edges"])), "edges")
            require(f"{float(expected):.6f}" == row["exact_mean"], "exact mean")
            null = [int(r[scope]) for r in draws[name]]
            tail = sum(d <= sum(edges) for d in null)
            require(len(null) == 9999 and tail == int(row["lower_eq"]) and
                    float(row["p"]) == (1+tail)/10000, "tail")
            print(name, scope, len(edges), sum(edges), tail)


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[4]))
