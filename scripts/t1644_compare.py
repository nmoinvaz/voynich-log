"""T1644: judge counts.json against T1633 under plan.md. usage: t1644_compare.py COUNTS CHECKS"""
import csv
import io
import json
import math
import subprocess
import sys

SCORE = ("origin/runs/i1236-t1633", "results/t1633/score.md")
CONTROL = ("origin/runs/i1236-t1633", "results/t1633/control.md")
PAIRS_MD = ("origin/runs/i1222-t1619", "results/t1619/pairs.md")
PAIRS = ("origin/runs/i1222-t1619", "results/t1619/pairs.json")
N = 10000


def show(source):
    return subprocess.check_output(["git", "show", "%s:%s" % source]).decode("utf-8").splitlines()


def find(source, *needles, after=""):
    armed = not after
    for number, line in enumerate(show(source), 1):
        armed = armed or after in line
        if armed and all(n in line for n in needles):
            return "%s:%d" % (source[1], number), line
    raise LookupError("%s %s" % (source, needles))


def cells(line):
    return [c.strip().strip("`") for c in line.strip().strip("|").split("|")]


class Table:
    def __init__(self):
        self.rows = []

    def add(self, row, deciding, target, own, tol, ok, where, note=""):
        self.rows.append([row, "yes" if deciding else "no", target, own, tol,
                          "" if ok is None else "pass" if ok else "FAIL", where, note])

    def equal(self, row, deciding, target, own, where):
        self.add(row, deciding, target, own, "equal", target == own, where)

    def near(self, row, deciding, target, own, tol, where, places, note=""):
        self.add(row, deciding, "%.*f" % (places, target), "%.*f" % (places, own), "%.*f" % (places, tol),
                 abs(own - target) <= tol, where, note)


def p_row(table, name, target, own, where):
    hits_t = max(0, round(target * (N + 1)) - 1)
    if hits_t == 0 or own["hits"] == 0:
        pbar = (hits_t + own["hits"] + 1) / (2 * N + 2)
        se = math.sqrt(2 * pbar * (1 - pbar) / N)
    else:
        se = math.sqrt((target * (1 - target) + own["p"] * (1 - own["p"])) / N)
    table.near(name, True, target, own["p"], 4 * se + 0.00005, where, 5, "hits %d" % own["hits"])


def count_row(table, name, target, own, where):
    if target in (0, 20) or own in (0, 20):
        pbar = (target + own + 1) / 42
        se = math.sqrt(2 * pbar * (1 - pbar) / 20)
    else:
        se = math.sqrt((target / 20 * (1 - target / 20) + own / 20 * (1 - own / 20)) / 20)
    table.near(name, True, target, own, 4 * se * 20 + 0.5, where, 2)


def main():
    with open(sys.argv[1], encoding="utf-8") as handle:
        got = json.load(handle)
    theirs = json.loads("\n".join(show(PAIRS)))
    table = Table()
    for name in ("GC2a", "IT2a"):
        own = got[name]
        deciding = True
        where, line = find(PAIRS_MD, "mid-line tokens.", after="## " + name)
        words = line.replace(",", "").split()
        table.equal(name + " lines", deciding, int(words[0]), own["lines"], where)
        table.equal(name + " mid-line tokens", deciding, int(words[2]), own["mid_tokens"], where)
        eligible = {c: v["pairs"] for c, v in theirs[name]["classes"].items() if v["eligible"]}
        table.equal(name + " eligible classes", deciding, len(eligible), len(own["names"]), PAIRS[1] + ":1")
        table.equal(name + " class names", deciding, " ".join(sorted(eligible)), " ".join(own["names"]),
                    PAIRS[1] + ":1")
        for c in sorted(eligible):
            same = sorted(eligible[c]) == sorted(own["pairs"].get(c, []))
            table.equal("%s twins %s" % (name, c), deciding, "%d listed" % len(eligible[c]),
                        "%d listed" % len(eligible[c]) if same else "differs", PAIRS[1] + ":1")
        heading = "## " + name
        where, line = find(SCORE, "Q = ", "Null Q", after=heading)
        q_t = float(line.split("Q = ")[1].split(",")[0])
        p_t = float(line.split("p = ")[1].split(". ")[0])
        table.near(name + " Q", True, q_t, own["all"]["q"], 4 * math.sqrt(2) * own["all"]["se"] + 0.005,
                   where, 2)
        p_row(table, name + " p", p_t, own["all"], where)
        null = line.split("Null Q: ")[1].rstrip(".")
        for label, key in (("mean ", "mean"), ("95th percentile ", "q95"), ("99th ", "q99"), ("max ", "max")):
            value = float(null.split(label)[1].split(",")[0])
            table.add("%s null Q %s" % (name, key), False, "%.2f" % value, "%.2f" % own["all"][key], "", None,
                      where)
        for row in own["rows"]:
            where, line = find(SCORE, "| `%s` |" % row["class"], after=heading)
            part = cells(line)
            twins, d_t, sd_t, z_t = int(part[1]), float(part[2]), float(part[3]), float(part[4])
            judged = name == "GC2a"
            table.equal("%s %s twin count" % (name, row["class"]), judged, twins, row["twins"], where)
            table.equal("%s %s D" % (name, row["class"]), judged, "%+.4f" % d_t, "%+.4f" % row["d"], where)
            tol = 4 * math.sqrt((z_t ** 2 + row["z"] ** 2) / (2 * N)) + 0.005
            table.near("%s %s z" % (name, row["class"]), judged, z_t, row["z"], tol, where, 3,
                       "exact-sd z %+.3f" % row["z_exact"])
            table.add("%s %s null sd" % (name, row["class"]), False, "%.4f" % sd_t, "%.4f" % row["sd"], "",
                      None, where, "exact %.5f" % row["sd_exact"])
            table.add("%s %s share %%" % (name, row["class"]), False, part[5].rstrip("%"),
                      "%.1f" % (100 * row["share"]), "", None, where)
            table.add("%s %s p without" % (name, row["class"]), False, part[6], "%.4f" % row["p_without"], "",
                      None, where)
            table.equal("%s %s further right" % (name, row["class"]), False, part[7].strip("`"), row["right"],
                        where)
            table.equal("%s %s length-stratified" % (name, row["class"]), False, part[9],
                        "%+.4f" % row["stratified"], where)
        for key, label in (("benched", "| holding ch"), ("free", "| holding none")):
            where, line = find(SCORE, label, after=heading)
            part = cells(line)
            split = own["split"][key]
            judged = name == "GC2a"
            table.equal("%s split %s classes" % (name, key), judged, int(part[1]), len(split["classes"]), where)
            table.near("%s split %s Q" % (name, key), judged, float(part[2]), split["q"],
                       4 * math.sqrt(2) * split["se"] + 0.005, where, 2)
            if judged:
                p_row(table, "%s split %s p" % (name, key), float(part[3]), split, where)
            else:
                table.add("%s split %s p" % (name, key), False, part[3], "%.4f" % split["p"], "", None, where)
        where, line = find(SCORE, "Form with fewer strokes further right", after=heading)
        part = line.split(": ")[1].split()
        table.equal(name + " fewer strokes further right", name == "GC2a",
                    "%s of %s" % (part[0], part[2]), "%d of %d" % tuple(own["fewer_strokes_right"]), where)
    control = got["control"]
    for label, key, row in (("planted", "planted", "| planted |"), ("unplanted", "unplanted", "| unplanted |"),
                            ("planted at T1619 p", "planted_single_p", "| planted at T1619 p |")):
        where, line = find(CONTROL, row)
        part = cells(line)
        target = int(part[1].split()[0])
        arm = control[key]
        if key == "planted_single_p":
            table.add(label + " passes", False, target, arm["passes"], "", None, where)
        else:
            count_row(table, label + " passes", target, arm["passes"], where)
        for column, value in ((3, "low"), (4, "median"), (5, "high")):
            table.add("%s %s Q" % (label, value), False, part[column], "%.2f" % arm[value], "", None, where)
    for c, name in enumerate(got["GC2a"]["names"]):
        where, line = find(CONTROL, "| `%s` |" % name)
        part = cells(line)
        for label, column, value in (("move p T1619", 2, "%.4f" % control["p_single"][c]),
                                     ("move p joint", 3, "%.4f" % control["p_joint"][c]),
                                     ("signed D calibration", 4, "%+.4f" % control["achieved_cal"][c]),
                                     ("signed D planted", 5, "%+.4f" % control["planted"]["signed"][c])):
            table.add("%s %s" % (name, label), False, part[column], value, "", None, where)
    where, _ = find(CONTROL, "Gate: passes")
    table.equal("control gate passes", True, True, control["gate"], where)
    where, _ = find(SCORE, "Verdict: **supported**")
    p = got["GC2a"]["all"]["p"]
    call = "control-failed" if not control["gate"] else "supported" if p < 0.01 else \
        "refuted" if p > 0.05 else "mixed"
    table.equal("call", True, "supported", call, where)
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(["row", "deciding", "t1633", "own", "tolerance", "result", "source", "note"])
    writer.writerows(table.rows)
    with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text.getvalue())
    deciding = [r for r in table.rows if r[1] == "yes"]
    print("deciding", len(deciding), "failed", sum(r[5] == "FAIL" for r in deciding))
    print("other failed", sum(r[5] == "FAIL" for r in table.rows if r[1] == "no"))
    for r in table.rows:
        if r[5] == "FAIL":
            print(",".join(map(str, r)))


if __name__ == "__main__":
    main()
