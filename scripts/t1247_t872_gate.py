"""Check first-slot power with the split between labels and lines hidden."""
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t862_gate as exact
import t863_gate as base
from t840_gate import Label, original, require, table

OUT = HERE.parent / "results/t1247/replay"


def save(name, header, rows):
    path = OUT / (name+".csv")
    data = table(header, rows)
    if "--verify" in sys.argv:
        require(path.read_bytes() == data, name)
    else:
        path.write_bytes(data)


def reproduce():
    rows = []
    for name, target in zip(base.TARGETS, (70, 74)):
        keep, _ = base.sample(name)
        counts = base.margins(keep)
        rows.extend((name, pg, num, n, k) for (pg, num), (n, k) in zip(keep, counts))
        x = base.score(tuple(w.startswith("o") for w in words) for words, _ in keep.values())
        require(x == target, "original X")
    base.save("margins", "reading page locus n k", rows, True)


def parse(lines):
    kinds = {kind: defaultdict(list) for kind in "LP"}
    for line in lines:
        m = original.LOC.match(line)
        if not m or m[3] not in kinds:
            continue
        t = re.sub(r"<!.*?>", "", m[4])
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = t.replace("<->", ".").replace("<~>", ".").replace("{", "").replace("}", "")
        t = re.sub(r"<[^>]*>", "", t)
        label = Label(tuple(filter(None, re.split("[.,]", t))), "," in t)
        kinds[m[3]][m[1], int(m[2])].append(label)
    return tuple(base.select(kinds[kind])[0] for kind in "LP")


def index(keep):
    out = defaultdict(list)
    for (page, num), (words, comma) in keep.items():
        n = len(words)
        k = sum(w.startswith("o") for w in words)
        out[page, n, k].append(words)
    return out


def match(name, labels, lines):
    left, right = index(labels), index(lines)
    pn = {key[:2] for key in right}
    mixed = [key for key in left if 0 < key[2] < key[1]]
    n_match = [key for key in mixed if key[:2] in pn]
    rows = []
    for key in sorted(n_match):
        if key not in right:
            continue
        pool = left[key]+right[key]
        count = sum(words[0].startswith("o") for words in pool)
        rows.append((key, len(left[key]), len(right[key]), count))
    coverage = (name, len(labels), len(lines), sum(len(left[k]) for k in mixed),
                sum(len(left[k]) for k in n_match), sum(r[1] for r in rows),
                sum(r[2] for r in rows), len(rows), sum(0 < d < l+p for _, l, p, d in rows))
    return rows, coverage


def fixture():
    exact.fixture()
    a, b = parse(["<f1r.1,@L0> oa<->bb", "<f1r.1,@P0> aa<~>ob",
                  "<f1r.2,@P0> ch.oa.aa", "<f1r.3,@P0> oa,bb",
                  "<f1r.4,@L0> oa.aa", "<f1r.4,@L0> oa.aa"])
    if "--mutate=gap" in sys.argv:
        b.pop(("f1r", 1))
    require(match("", a, b)[0] == [(("f1r", 2, 1), 1, 2, 2)] and len(a) == 1 and len(b) == 2,
            "split, bad piece and duplicate")
    require(exact.distribution([("a", 2, 1, 3), ("b", 1, 2, 0)]) == [0, 0, 1], "constants")


def gate():
    reproduce()
    fixture()
    rng = Random(872)
    frozen, coverage, trials, summary = [], [], [], []
    ok = True
    for name in base.TARGETS:
        path = Path(sys.argv[1]) / "voynich_20261028/data" / (name+"-n.txt")
        with path.open(encoding="utf-8") as f:
            rows, cover = match(name, *parse(f))
        coverage.append(cover)
        frozen.extend((name, *key, l, p, d) for key, l, p, d in rows)
        w = exact.distribution(rows)
        cut = exact.cutoff(w)
        for odds in (1, 4):
            cdf = list(accumulate(v*odds**i for i, v in enumerate(w)))
            calls = 0
            for trial in range(200):
                x = bisect_right(cdf, rng.randrange(cdf[-1]))
                calls += x >= cut
                trials.append((name, odds, trial, x, int(x >= cut)))
            ok &= calls <= 16 if odds == 1 else calls >= 160
            summary.append((name, odds, cut, len(w)-1, calls, f"{1-cdf[cut-1]/cdf[-1]:.8f}"))
    save("coverage", "reading L P mixed_L same_n_L matched_L matched_P strata variable", coverage)
    save("margins", "reading page n k L P pooled_o_first", frozen)
    save("trials", "reading odds trial synthetic_X call", trials)
    save("gate", "reading odds cut maximum calls exact_probability", summary)
    print(coverage, summary, "pass" if ok else "untestable")
    return ok


if __name__ == "__main__":
    if not gate():
        raise SystemExit(2)
