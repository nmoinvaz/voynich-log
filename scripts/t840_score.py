"""Account for eligible label words by locus and reason for exclusion."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t840_gate as g


def aggregate(scope, rows):
    for category in (*g.CLASSES, "all"):
        group = [r for r in rows if category in ("all", r.group)]
        raw, rejected, short, net = (sum(r.delta(i) for r in group) for i in range(4))
        gain = sum(max(0, r.delta()) for r in group)
        loss = sum(max(0, -r.delta()) for r in group)
        g.require(raw-rejected-short == net == gain-loss, "group accounting")
        yield [scope, category, len(group), sum(r.left[-1] for r in group),
               sum(r.right[-1] for r in group), raw, -rejected, -short, gain, loss, net]


def score(repo):
    with (g.OUT / "gate.csv").open() as f:
        frozen = {r["reading"]: r for r in csv.DictReader(f)}
    admitted, extended, coverage = [], [], []
    for name, expected in g.TARGETS.items():
        path = repo / "voynich_20261028/data" / (name+"-n.txt")
        source = frozen[name]
        g.require(source["T409_order"] == "exact" and
                  source["sha256"] == sha256(path.read_bytes()).hexdigest(), "gate or file")
        data, n, omitted = g.inventory(path)
        g.require(n == expected, "eligible count")
        admitted.append(data)
        with path.open(encoding="utf-8", errors="replace") as f:
            all_labels, words = g.parse(f, [], True)
        extended.append(all_labels)
        for page, num, code, lab in omitted:
            raw, bad, short, kept = g.counts([lab])
            coverage.append([name, page, num, code, raw, raw, 0, bad, short, kept])
            g.require(len(words) == n + kept, "locator accounting")
    summary, details = [], []
    primary = g.compare(*admitted)
    extra = g.compare(*extended)
    for scope, rows in (("T409", primary), ("no_comma", [r for r in primary if not r.comma]),
                        ("all_locators", extra)):
        summary.extend(aggregate(scope, rows))
        if scope != "no_comma":
            details.extend([scope, *r.key, r.group, int(r.comma), *r.left, *r.right,
                            r.delta()] for r in rows)
    g.require(sum(r.left[-1] for r in primary) == 1072 and
              sum(r.right[-1] for r in primary) == 945 and
              sum(g.totals(primary).values()) == 127, "T409 reconciliation")
    reverse = g.compare(*reversed(admitted))
    g.require(g.totals(reverse) == {k:-v for k, v in g.totals(primary).items()}, "reversal")
    g.save("coverage", "reading page number locator raw locator_loss T409_kept "
           "if_admitted_bad if_admitted_short if_admitted_kept", coverage)
    g.save("loci", "scope page number class comma ZL_raw ZL_bad ZL_short ZL_kept "
           "IT_raw IT_bad IT_short IT_kept net", details)
    g.save("summary", "scope class keys ZL IT raw_delta material_effect short_effect "
           "ZL_surplus IT_surplus net", summary)
    print((g.OUT / "summary.csv").read_text(), end="")
    print((g.OUT / "coverage.csv").read_text(), end="")
    print(g.decision(g.totals(primary)["identical"]))


if __name__ == "__main__":
    score(Path(sys.argv[1]))
