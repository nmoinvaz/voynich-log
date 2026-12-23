"""Compare the recount with T619 and measure each unstated step.
Usage: t1265_checks.py IVTFF_DIR OUT_DIR (after t1265_count.py has written OUT_DIR)"""
import csv
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1265_count as count

MD = "results/t619/t619.md"
# reading, match, t619.md line, slots, groups, gap, SD, z
TABLE = [
    ("ZL3b", "Frame", 15, 9691, 540, "11.496", "0.929", "12.37"),
    ("ZL3b", "Frame + section", 16, 9056, 535, "11.351", "0.961", "11.81"),
    ("ZL3b", "Frame + section + q", 17, 5623, 823, "8.192", "0.995", "8.23"),
    ("ZL3b", "Frame + page + q", 18, 1218, 427, "8.264", "2.181", "3.79"),
    ("IT2a", "Frame", 19, 9661, 533, "11.235", "0.929", "12.10"),
    ("IT2a", "Frame + section", 20, 8970, 532, "10.863", "0.961", "11.31"),
    ("IT2a", "Frame + section + q", 21, 5668, 836, "7.969", "1.008", "7.90"),
    ("IT2a", "Frame + page + q", 22, 1295, 454, "6.652", "2.047", "3.25"),
]
# reading, match, column, value as printed in F689
F689 = [
    ("ZL3b", "Frame", "gap", "11.5"), ("ZL3b", "Frame", "z", "12.4"),
    ("ZL3b", "Frame + section", "gap", "11.4"), ("ZL3b", "Frame + section", "z", "11.8"),
    ("ZL3b", "Frame + section + q", "gap", "8.2"), ("ZL3b", "Frame + section + q", "z", "8.2"),
    ("ZL3b", "Frame + section + q", "slots", "5623"),
    ("ZL3b", "Frame + page + q", "gap", "8.3"), ("ZL3b", "Frame + page + q", "z", "3.8"),
    ("ZL3b", "Frame + page + q", "slots", "1218"),
    ("IT2a", "Frame + section + q", "gap", "8.0"), ("IT2a", "Frame + section + q", "z", "7.9"),
    ("IT2a", "Frame + page + q", "gap", "6.7"), ("IT2a", "Frame + page + q", "z", "3.3"),
]
CONTROLS = {"ZL3b": (7, (20, 19, 20)), "IT2a": (8, (20, 20, 20))}


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def main(data, out):
    counts = {}
    for r in read(os.path.join(out, "counts.csv")):
        if r["match"] != "Frame" or r["pool"] == "all":
            counts[r["reading"], r["match"]] = r
    checks = []

    def add(name, theirs, ours, tolerance, ok, source):
        checks.append([name, theirs, ours, tolerance, "yes" if ok else "no", source])

    def exact(name, theirs, value, source):
        places = len(theirs.partition(".")[2])
        ours = f"{float(value):.{places}f}"
        add(name, theirs, ours, "equal at printed precision", ours == theirs, source)

    def matched_null(name, theirs, row, source):
        z = float(row["z_mc"])
        limit = 3 * math.sqrt((1 + z * z / 2) / count.MC_DRAWS)
        add(name, theirs, f"{z:.4f}", f"{limit:.4f}", abs(float(theirs) - z) <= limit, source)

    for reading, match, line, *values in TABLE:
        row, source = counts[reading, match], f"{MD}:{line}"
        for column, theirs in zip(("slots", "groups", "gap", "sd", "z"), values):
            exact(f"{reading} {match} {column}", str(theirs), row[column], source)
        matched_null(f"{reading} {match} z matched null", values[-1], row, source)
    for reading, match, column, theirs in F689:
        row, name = counts[reading, match], f"F689 {reading} {match} {column}"
        exact(name, theirs, row[column], "findings.csv:690")
        if column == "z":
            matched_null(name + " matched null", theirs, row, "findings.csv:690")

    draws = {r["reading"]: r for r in read(os.path.join(out, "controls.csv"))}
    for reading, (line, values) in CONTROLS.items():
        n = int(draws[reading]["draws"])
        for column, theirs in zip(("pair", "register", "shuffled"), values):
            p = (int(draws[reading][column]) + 1) / (n + 2)
            limit = 3 * math.sqrt(20 * p * (1 - p) * (1 + 20 / n))
            add(f"{reading} control {column} of 20", theirs, f"{20 * p:.4f}", f"{limit:.4f}",
                abs(theirs - 20 * p) <= limit, f"{MD}:{line}")
    for r in read(os.path.join(out, "controls_seed619.csv")):
        got = tuple(int(r[c]) for c in ("pair", "register", "shuffled"))
        line, values = CONTROLS[r["reading"]]
        if r["mutation"] == "none":
            add(f"{r['reading']} controls seed 619", "/".join(map(str, values)),
                "/".join(map(str, got)), "equal", got == values, f"{MD}:{line}")
        else:
            add(f"{r['reading']} drop-pair pair detections", 0, got[0], "equal", got[0] == 0,
                "results/t619/README.md:29")

    for reading, line, reference in (("ZL3b", 15, .115), ("IT2a", 19, .112)):
        gap = float(counts[reading, "Frame"]["gap"]) / 100
        add(f"{reading} T383d2 reproduction", reference, f"{gap:.6f}", "0.001",
            abs(gap - reference) <= .001, "results/t619/plan.md:9")
    for reading in ("ZL3b", "IT2a"):
        gap = float(counts[reading, "Frame + section + q"]["gap"])
        add(f"{reading} README about eight points", 8, f"{gap:.3f}", "rounds to 8",
            round(gap) == 8, "results/t619/README.md:3")
    favored = all(float(counts[r, "Frame + section + q"]["z"]) >= 3 for r in ("ZL3b", "IT2a"))
    add("fixed rule reading", "residual pair", "residual pair" if favored else "other", "equal",
        favored, f"{MD}:24")

    write(os.path.join(out, "checks.csv"), "name T619 recount tolerance pass source", checks)
    unstated(data, out)
    for c in checks:
        if c[4] == "no":
            print("FAIL", c)
    print(len(checks), "checks,", sum(c[4] == "no" for c in checks), "failing")


def summary(data, conv):
    result = {}
    for reading, filename in count.FILES:
        records, _ = count.slots(os.path.join(data, filename), conv)
        for match, label in enumerate(count.MATCHES):
            pool, groups = next(iter(count.rows_for(records, match)))
            gap = count.stat(groups)[0]
            result[reading, label] = (sum(a + b for a, b, _, _ in groups), len(groups), 100 * gap)
    return result


def unstated(data, out):
    steps = [
        ("comma (uncertain space)", "comma", "read as an ordinary space; the link holds",
         "comma breaks the link", "scripts/t328_gap_junction.py:20"),
        ("<~> mark", "tilde", "deleted, so the two sides join into one word",
         "a break between two words", "scripts/t328_gap_junction.py:20"),
        ("twin frame", "frame", "every ch/sh in the word masked, plus the slot index",
         "only the slot itself masked", "scripts/t383_context.py:63"),
        ("lines without Currier $L", "nolang", "dropped",
         "kept as their own section", "scripts/t328_gap_junction.py:25"),
        ("page names", "pages", "only f<number><r|v> names",
         "every page name", "scripts/t328_gap_junction.py:16"),
    ]
    judged = summary(data, count.CODE)
    rows = []
    for step, key, theirs, mine, where in steps:
        other = summary(data, dict(count.CODE, **{key: count.BLIND[key]}))
        effect = "; ".join(
            f"{r} {m}: slots {judged[r, m][0]}->{other[r, m][0]}, gap {judged[r, m][2]:.3f}->{other[r, m][2]:.3f}"
            for r, m in judged if other[r, m] != judged[r, m])
        rows.append([step, theirs, mine, where, effect or "none"])
    rows += [
        ("Currier section", "page variable $L, A or B", "same", "scripts/t328_gap_junction.py:18", "none"),
        ("locus types", "paragraph loci only", "same", "scripts/t328_gap_junction.py:19", "none"),
        ("glyphs", "cth, ckh, cph, cfh, ch, sh are single glyphs",
         "single letters; only changes how the slot index is counted", "scripts/song_check.py:22", "none"),
        ("line q share and sh/ch plants", "share over retained words; plants are Bernoulli draws",
         "same", "scripts/t619_plume.py:67", "none"),
        ("control draw order", "one shuffle per repeat, shared by both plants; 20 draws",
         "shared shuffle; 400 draws from seed 1265", "scripts/t619_plume.py:93",
         "counts per 20 agree within tolerance; seed 619 gives T619's counts exactly"),
    ]
    write(os.path.join(out, "unstated.csv"),
          "step reviewed_convention recount_blind_choice code effect", rows)


def write(path, header, rows):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
