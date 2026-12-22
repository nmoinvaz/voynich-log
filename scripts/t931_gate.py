"""Reproduce the pooled sample and test sorted initials under local filtering."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t652_power as power
import t929_gate as source
import t929_score as slots
from t929_gate import require, old, ROOT, DL

OUT = ROOT.parent / "t931"


def save(name, header, rows, verify=False):
    f = StringIO()
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    path = OUT / (name + ".csv")
    data = f.getvalue().encode()
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, "replay " + name)
    else:
        path.write_bytes(data)


def decision(n):
    return "supported" if not n else "refuted" if n >= 6 else "undecided"


def measure(rows):
    cells = old.moments(rows)
    observed = Counter(r[0] for r in rows)
    return {g: (c, observed[g]) for g, c in cells.items()}


def check_toy(changed):
    rows = [list("abcc") for _ in range(100)] + [list("ba") for _ in range(100)]
    cells = measure(rows)
    a, n = cells["a"]
    require(n + int(changed) == 100, "toy opening count")
    require((a.total, a.mu, a.var) == (200, 75, Fraction(175, 4)), "toy moments")
    c, m = cells["c"]
    require(m == 0 and c.hit(m, False) and not a.hit(n, True), "toy calls")
    require([decision(i) for i in (0, 1, 5, 6)] ==
            ["supported", "undecided", "undecided", "refuted"], "verdict bounds")


def baseline():
    check_toy("--mutate=count" in sys.argv)
    try:
        check_toy(True)
    except ValueError as exc:
        require(str(exc) == "toy opening count", "wrong rejection")
    else:
        raise ValueError("accepted changed count")
    with redirect_stdout(StringIO()) as report:
        native = power.screen(Path(sys.argv[1]), DL, None)
    require(report.getvalue().encode() == (ROOT / "candidates.md").read_bytes(), "screen")
    with redirect_stdout(StringIO()) as report:
        print("# T652 · Opening counts in the frozen sample")
        old.measure(native)
    require(report.getvalue().encode() == (ROOT / "t652.md").read_bytes(), "native score")
    print("T652 screen and native score verified", flush=True)
    args = sys.argv
    try:
        sys.argv = args + ["--verify"]
        slots.check()
        samples = source.gate()
        slots.compare(samples)
    finally:
        sys.argv = args
    require(list(samples) == list(native) and len(samples) == 21, "IDs")
    return native, samples


def later(sample):
    blocks, pool, _ = sample
    vocab = source.vocabulary(blocks) if pool else None
    return [row for block in blocks for start, row in source.stream(block, vocab)[1] if not start]


def gate(verify=False):
    native, samples = baseline()
    with (source.OUT / "summary.csv").open() as f:
        sizes = {r["id"]: int(r["after"]) for r in csv.DictReader(f)}
    report = []
    for key, sample in samples.items():
        rows = [sorted(row) for row in later(sample)]
        require(len(rows) == sizes[key], "later count " + key)
        cells, pair, false, hits = old.controls(rows)
        passed = power.admit(len(rows), false, hits, None)
        report.append((key, len(rows), len(cells), *(pair or ("", "")), false, hits, int(passed)))
    save("gate", "id later eligible low high false_pairs recovered pass", report, verify)
    require(all(r[-1] for r in report), "control-failed")
    print("Gate passed", len(report), sum(r[1] for r in report), flush=True)
    return native, samples


if __name__ == "__main__":
    gate()
