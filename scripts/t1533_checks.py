"""Compare the recount with T913's printed values.
Usage: t1533_checks.py COUNTS.csv CHECKS.csv
"""
import csv
import math
import sys

N = 500
README, HITS, GATE = "results/t913/README.md", "results/t913/hits.csv", "results/t913/gate.csv"


def main(counts, out):
    own = {(r["text"], r["case"], r["name"]): float(r["value"]) for r in csv.DictReader(open(counts))}
    rows, gate_ok = [], {}

    def put(name, source, target, value, tolerance, passed, deciding=True):
        rows.append([name, source, target, value, tolerance, "yes" if deciding else "no",
                     "" if passed is None else ("pass" if passed else "FAIL")])

    def near(name, source, printed, value, tolerance, deciding=True):
        put(name, source, printed, f"{value:.6g}", f"{tolerance:.6g}",
            abs(float(printed) - value) <= tolerance + 1e-12, deciding)

    for text, case, name, printed, line in [
            ("ZL3b", "text", "rare", 6275, 47), ("ZL3b", "text", "common", 21824, 47),
            ("IT2a", "text", "rare", 6185, 38), ("timm", "control", "rare", 3162, 36),
            ("timm", "control", "hits", 3493, 36)]:
        near(f"{text} {name}", f"{README}:{line}", str(printed), own[text, case, name], 0)

    for name, printed, line in (("A", ".112", 22), ("se", ".039", 22), ("p", ".004", 22)):
        value = own["timm", "control", name]
        if name == "A":
            put("timm A", f"{README}:{line}", printed, f"{value:.6g}", "printed digits", f"{value:.3f}"[1:] == printed)
            continue
        if name == "se":
            se = [float(printed), value]
            tolerance = 4 * math.hypot(*(s / math.sqrt(20000) for s in se)) + .0005
        else:
            tolerance = 4 * math.hypot(*(math.sqrt(q * (1 - q) / 100000) for q in (float(printed), value))) + .0005
        near(f"timm {name}", f"{README}:{line}", printed, value, tolerance)

    counts500 = [("unplanted", "supported", (7, 2), 13), ("unplanted", "reversed", (9, 2), 14),
                 ("planted", "supported", (195, 206), 15), ("planted", "refuted", (4, 1), 16),
                 ("unplanted", "refuted", (160, 152), 17)]
    for case, name, printed, line in counts500:
        for reading, target in zip(("ZL3b", "IT2a"), printed):
            value = int(own[reading, case, name])
            a, b = target / N, value / N
            if {target, value} & {0, N}:
                pooled = (target + value + 1) / (2 * N + 2)
                a = b = pooled
            tolerance = 4 * math.sqrt((a * (1 - a) + b * (1 - b)) / N) * N + .5
            near(f"{reading} {case} {name}", f"{README}:{line}", str(target), value, tolerance)

    for reading, mean_a, se, column in (("ZL3b", ".084", ".040", 0), ("IT2a", ".088", ".041", 1)):
        for name, printed in (("A", mean_a), ("se", se)):
            tolerance = 4 * math.sqrt(2) * own[reading, "planted", "sd_" + name] / math.sqrt(N) + .0005
            near(f"{reading} planted mean {name}", f"{README}:18", printed,
                 own[reading, "planted", "mean_" + name], tolerance)

    for reading, total, above, below, line, hline in (("ZL3b", "2546", "1270.6", "1275.4", 37, 2),
                                                      ("IT2a", "2400", "1198.2", "1201.7", 38, 3)):
        for name, printed, half, source in (("hits", total, .5, f"{README}:{line}"),
                                            ("hits_above", above, .05, f"{HITS}:{hline}"),
                                            ("hits_below", below, .05, f"{HITS}:{hline}")):
            tolerance = 4 * math.sqrt(2) * own[reading, "unplanted", "sd_" + name] / math.sqrt(N) + half
            near(f"{reading} copies mean {name}", source, printed, own[reading, "unplanted", "mean_" + name],
                 tolerance)

    for reading, printed, line in (("ZL3b", 116, 7), ("IT2a", 112, 9)):
        value = int(own[reading, "planted", "plants"])
        put(f"{reading} plants", f"{GATE}:{line}", printed, value, "none set (calibrated by draw)", None, False)
        rows[-1][6] = "same" if value == printed else "differs"
    for reading, printed, se, line in (("ZL3b", "-.0036", ".0411", 6), ("IT2a", "-.0023", ".0422", 8)):
        for name, target in (("A", printed), ("se", se)):
            tolerance = 4 * math.sqrt(2) * own[reading, "unplanted", "sd_" + name] / math.sqrt(N) + .00005
            near(f"{reading} unplanted mean {name}", f"{GATE}:{line}", target,
                 own[reading, "unplanted", "mean_" + name], tolerance, False)

    passes = []
    for reading, logged in (("ZL3b", (True, True, False, True)), ("IT2a", (True, True, False, True))):
        got = (own[reading, "unplanted", "supported"] <= 10, own[reading, "unplanted", "reversed"] <= 10,
               own[reading, "planted", "supported"] >= 400, own[reading, "planted", "refuted"] <= 25)
        for name, line, then, now in zip(("unplanted supported <= 10", "unplanted reversed <= 10",
                                          "planted supported >= 400", "planted refuted <= 25"),
                                         (13, 14, 15, 16), logged, got):
            put(f"{reading} bar {name}", f"{README}:{line}", "met" if then else "not met",
                "met" if now else "not met", "same outcome", then == now)
        passes.append(all(got))
        below = own[reading, "unplanted", "refuted"] < 250
        put(f"{reading} bar unplanted refuted under 250", f"{README}:17", "under", "under" if below else "not under",
            "same outcome", below)
    timm_ok = own["timm", "control", "A"] > 0 and own["timm", "control", "p"] <= .01
    put("timm gate", f"{README}:22", "passes", "passes" if timm_ok else "fails", "same outcome", timm_ok)
    call = "gate passes" if all(passes) and timm_ok else "control-failed"
    put("call", f"{README}:3", "control-failed", call, "exact", call == "control-failed")

    for text, line in (("latin", 23), ("italian", 24), ("naibbe", 25)):
        put(f"{text} control row", f"{README}:{line}", "as printed", "not rebuilt", "", None, False)

    with open(out, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "source", "T913", "recount", "tolerance", "deciding", "pass"])
        w.writerows(rows)
    print(sum(r[5] == "yes" for r in rows), "deciding,", sum(r[5] == "yes" and r[6] == "FAIL" for r in rows), "failing")
    for r in rows:
        if r[6] == "FAIL":
            print("FAIL", *r)


if __name__ == "__main__":
    main(*sys.argv[1:])
