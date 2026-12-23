"""Compare the T882 replay with its committed files and quoted numbers."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT/"results/t882"
NEW = ROOT/"results/t1249/replay"
READINGS = ("ZL3b", "IT2a")


def rows(name):
    with (NEW/(name+".csv")).open() as handle:
        return list(csv.DictReader(handle))


def find(path, pattern):
    for number, text in enumerate((ROOT/path).read_text().splitlines(), 1):
        match = re.search(pattern, text)
        if match:
            return f"{path}:{number}", [g.replace(",", "") for g in match.groups()]
    sys.exit(f"missing {pattern} in {path}")


def main():
    out, failed = [], 0

    def check(label, source, old, new):
        nonlocal failed
        same = str(old) == str(new)
        failed += not same
        out.append((label, source, old, new, "yes" if same else "NO"))

    for name in ("coverage", "gate", "margins", "trials"):
        old, new = ((d/(name+".csv")).read_bytes() for d in (OLD, NEW))
        check(name+".csv SHA-256", f"results/t882/{name}.csv",
              sha256(old).hexdigest()[:16], sha256(new).hexdigest()[:16])

    gate = {(r["reading"], int(r["odds"])): r for r in rows("gate")}
    margins = rows("margins")
    coverage = {r["reading"]: r for r in rows("coverage")}
    trials = rows("trials")

    def short(value, places):
        return f"{float(value):.{places}f}".lstrip("0")

    slots = {n: sum(int(r["single_glyphs"]) for r in margins if r["reading"] == n)
             for n in READINGS}
    lines = {n: sum(r["reading"] == n for r in margins) for n in READINGS}
    calls = {key: sum(int(r["call"]) for r in trials
                      if (r["reading"], int(r["odds"])) == key) for key in gate}
    for key in gate:
        check(f"{key[0]} odds {key[1]} calls, trials.csv against gate.csv", "results/t882/gate.csv",
              gate[key]["calls"], calls[key])

    readme = "results/t882/README.md"
    for name in READINGS:
        null, plant = gate[name, 1], gate[name, 2]
        source, old = find(readme, rf"^\| {name} \| (\d+) \| (\d+) \| (\.\d+) \| (\d+) \| (\.\d+) \|")
        new = (null["cutoff"], null["calls"], short(null["exact_probability"], 6),
               plant["calls"], short(plant["exact_probability"], 6))
        for label, a, b in zip(("X cutoff", "null calls", "exact false-call rate",
                                "plant calls", "exact power"), old, new):
            check(f"{name} {label}", source, a, b)

    for pattern, field in ((r"Fewer than seven words", "short"), (r"Any unreadable word", "unreadable"),
                           (r"Second word longer than two glyphs", "long_second"),
                           (r"No other short interior word", "no_peer"), (r"Kept lines", "kept"),
                           (r"Kept lines with both lengths", "variable"),
                           (r"Single-glyph slots among all kept interiors", None)):
        source, old = find(readme, rf"^\| {pattern} \| ([\d,]+) \| ([\d,]+) \|")
        for name, a in zip(READINGS, old):
            b = coverage[name][field] if field else slots[name]
            check(f"{name} {pattern.lower()}", source, a, b)
    for name in READINGS:
        check(f"{name} margin rows against coverage kept", "results/t882/coverage.csv",
              coverage[name]["kept"], lines[name])
        source, (old,) = find("results/t882/plan.md", rf"^\| {name} \| \d+ \| \d+ \| ([0-9a-f]+) \|")
        frozen = sorted(((r["page"], int(r["locus"])), 1, int(r["short_slots"])-1,
                         int(r["single_glyphs"])) for r in margins if r["reading"] == name)
        check(f"{name} frozen margin hash", source, old, sha256(repr(frozen).encode()).hexdigest())

    it, zl = gate["IT2a", 2], gate["ZL3b", 2]
    found = "findings.csv"
    source, old = find(found, r"^F965,.*IT2a's simulated plant check found (\d+) of (\d+), (\w+) short of the (\d+) bar, "
                       r"though its exact power is (\.\d+) \(ZL (\d+), (\.\d+)\)")
    new = (it["calls"], sum(r["reading"] == "IT2a" and r["odds"] == "2" for r in trials),
           {3: "three"}.get(160-int(it["calls"]), 160-int(it["calls"])), 160,
           short(it["exact_probability"], 2), zl["calls"], short(zl["exact_probability"], 2))
    for label, a, b in zip(("IT2a plant calls", "IT2a plant trials", "IT2a shortfall", "bar",
                            "IT2a exact power", "ZL plant calls", "ZL exact power"), old, new):
        check("F965 "+label, source, a, b)
    source, old = find(found, r"^F965,.*ZL (\d+) lines and (\d+) one-glyph slots, IT2a (\d+) and (\d+); "
                       r"null calls (\d+) and (\d+) of (\d+)")
    new = (lines["ZL3b"], slots["ZL3b"], lines["IT2a"], slots["IT2a"], gate["ZL3b", 1]["calls"],
           gate["IT2a", 1]["calls"], sum(r["reading"] == "ZL3b" and r["odds"] == "1" for r in trials))
    for label, a, b in zip(("ZL lines", "ZL one-glyph slots", "IT2a lines", "IT2a one-glyph slots",
                            "ZL null calls", "IT2a null calls", "null trials"), old, new):
        check("F965 "+label, source, a, b)
    source, old = find("tasks.csv", r"^T882,.*ZL (\d+) lines and (\d+) one-glyph slots \(power (\.\d+)\), "
                       r"IT2a (\d+) and (\d+) \((\.\d+)\)")
    new = (lines["ZL3b"], slots["ZL3b"], short(zl["exact_probability"], 3),
           lines["IT2a"], slots["IT2a"], short(it["exact_probability"], 3))
    for label, a, b in zip(("ZL lines", "ZL slots", "ZL power", "IT2a lines", "IT2a slots",
                            "IT2a power"), old, new):
        check("T882 row "+label, source, a, b)

    with (ROOT/"results/t1249/compare.csv").open("w") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow("number source old replay same".split())
        writer.writerows(out)
    print("| Number | Source | T882 | Replay | Same |\n|---|---|---:|---:|---|")
    for row in out:
        print("| "+" | ".join(map(str, row))+" |")
    print(f"{len(out)} compared, {failed} differ")
    return int(failed > 0)


if __name__ == "__main__":
    sys.exit(main())
