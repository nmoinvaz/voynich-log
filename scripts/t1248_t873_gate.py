"""Power for a conditional comparison of P1 and P0 openings."""
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
from random import Random
import re
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t322_stacked_margin as stacked
import t442_ivtff as iv
import t862_gate as exact
from t824_gate import require, table

OUT = HERE.parent / "results/t1248/replay"
SIZES = {"ZL3b": (3184, 65), "IT2a": (3174, 66)}


def save(name, header, rows, verify=False):
    path = OUT/(name+".csv")
    data = table(header, rows)
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, name)
    else:
        path.write_bytes(data)


def sample(path, pages, clean=False):
    counts = Counter()
    groups = defaultdict(list)
    seen = set()
    for r in iv.read(path)[1]:
        if r["page"] not in pages or r["ltype"] not in ("P0", "P1"):
            continue
        key = r["page"], r["num"]
        require(key not in seen, "duplicate numeric key")
        seen.add(key)
        counts["keys"] += 1
        if r["pstart"]:
            continue
        counts["later"] += 1
        if len(r["toks"]) < 2 or (clean and "-" in r["seps"][1:]):
            continue
        first = "".join(r["toks"][0])
        if re.fullmatch("[a-z]+", first):
            groups[r["page"]].append((r["ltype"], first.startswith(("y", "t"))))
            counts["eligible"] += 1
    return {p: g for p, g in sorted(groups.items()) if len({t for t, _ in g}) == 2}, counts


def margins(groups):
    rows = []
    for pg, g in groups.items():
        p = sum(t == "P1" for t, _ in g)
        rows.append((pg, p, len(g)-p, sum(int(not y) for _, y in g)))
    return rows


def fixture():
    exact.fixture()
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/"toy.txt"
        text = """<f1r.1,@P0> y.aa
<f1r.2,+P0> <%>t.aa
<f1r.3,+P1> ?.y.aa
<f1r.4,+P0> y<->aa
<f1r.5,+P1> aa<~>t
<f1r.6,+P1> ta.aa
<f1r.7,+P1> y
<f2r.1,+P0> aa.aa
"""
        path.write_text(text.replace("?.y", "y") if "--mutate=promote" in sys.argv else text)
        pages = {"f1r", "f2r"}
        require(sample(path, pages)[0] == {"f1r":[("P0", True), ("P1", False), ("P1", True)]},
                "starts, unreadable first or gaps")
        require(not sample(path, pages, True)[0], "rematch pages without gaps")


def gate(verify=False):
    folder = Path(sys.argv[1])/"voynich_20261028/data"
    files = {name:folder/(name+"-n.txt") for name in SIZES}
    for name, path in files.items():
        pairs = stacked.pairs(stacked.lines(path))
        sizes = sum(a == b == "0" for *_, a, b in pairs), sum(r[-1] == "1" for r in pairs)
        require(sizes == SIZES[name], "original T322 pairs")
    fixture()
    pages = {p for p, h in iv.read(files["ZL3b"])[0].items() if h.get("L") in ("A", "B")}
    rng = Random(873)
    summary, trials, frozen, coverage = [], [], [], []
    passed = True
    for name, path in files.items():
        groups, counts = sample(path, pages)
        rows = margins(groups)
        coverage.append((name, *SIZES[name], counts["keys"], counts["later"], counts["eligible"],
                         len(rows), sum(r[1] for r in rows), sum(r[2] for r in rows)))
        frozen.extend((name, pg, p, q, p+q-d) for pg, p, q, d in rows)
        weights = exact.distribution(rows)
        cut = exact.cutoff(weights)
        n = sum(r[1] for r in rows)
        for odds in (1, 4):
            cdf = list(accumulate(v*odds**i for i, v in enumerate(weights)))
            calls = 0
            for rep in range(200):
                i = bisect_right(cdf, rng.randrange(cdf[-1]))
                calls += i >= cut
                trials.append((name, odds, rep, n-i, int(i >= cut)))
            passed &= calls <= 16 if odds == 1 else calls >= 160
            summary.append((name, odds, n-cut, calls, f"{(cdf[-1]-cdf[cut-1])/cdf[-1]:.8f}"))
    save("coverage", "reading stacked displaced keys later eligible pages P1 P0", coverage, verify)
    save("margins", "reading page P1 P0 positive", frozen, verify)
    save("gate", "reading odds_against upper_X calls exact_probability", summary, verify)
    save("trials", "reading odds_against trial synthetic_X call", trials, verify)
    print(coverage, summary, "pass" if passed else "untestable")
    return passed


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
