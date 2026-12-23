#!/usr/bin/env python3
"""Compare results/t719/t719.md and F831 with a recount. Usage: t1264_check.py PHASEDIR OUT.csv"""
import csv
import hashlib
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1264_recount import BASES, BLOCKS, CELLS, mean_sd  # noqa: E402

MD = "results/t719/t719.md"


def load(phase, name):
    with open(f"{phase}/{name}.json") as fh:
        return json.load(fh)


def digits(text):
    return len(text.split(".")[1]) if "." in text else 0


class Checks:
    def __init__(self):
        self.rows = []

    def exact(self, name, theirs, mine, where):
        shown = f"{mine:+.{digits(theirs)}f}" if theirs[0] in "+-" else f"{mine:.{digits(theirs)}f}"
        self.rows.append([name, theirs, shown, "exact", "yes" if shown == theirs else "no", where])

    def drawn(self, name, theirs, mine, se, where):
        tol = 3 * se + 0.5 * 10 ** -digits(theirs)
        ok = abs(float(theirs) - mine) <= tol
        self.rows.append([name, theirs, f"{mine:.{digits(theirs) + 2}f}", f"{tol:.4f}",
                          "yes" if ok else "no", where])

    def call(self, name, theirs, mine, where):
        self.rows.append([name, theirs, mine, "call", "yes" if theirs == mine else "no", where])

    def bound(self, name, theirs, mine, limit, where):
        self.rows.append([name, theirs, f"{mine:.4f}", f"{limit:.4f}",
                          "yes" if abs(mine) <= limit else "no", where])


def hand(phase, reading, cell):
    data = load(phase, f"cell_{reading}_{cell}")
    real = [mean_sd([b[i] for b in data["real"]]) for i in range(3)]
    widen = math.sqrt(1 + 1 / BLOCKS)
    return {"mz": (real[0][0], real[0][1] * widen), "sz": (real[1][0], real[1][1] * widen),
            "oe": (real[2][0], real[2][1] * widen), "gates": data["gates"]}


def shared(present, testable):
    decided = [h for h in "123" if testable[h]]
    if len(decided) < 2:
        return "untestable"
    n = sum(present[h] for h in decided)
    return "shared" if n == len(decided) else "one hand's" if n == 1 else "mixed"


def read(path):
    with open(path) as fh:
        return json.load(fh)


def files(checks, exact):
    """Junction counts from T719's JSON, and F831's claims that files agree."""
    keys = ("n", "mi_z", "same_oe", "same_z")
    for reading in ("ZL3b", "IT2a"):
        for cell in CELLS:
            path = f"results/t719/score_{reading}_{cell}.json"
            theirs, mine = read(path), exact[f"{reading}|{cell}"]
            for name, a, b in (("junctions", theirs["value"]["n"], mine["junctions"]),
                               ("words", theirs["words"], mine["words"])):
                checks.exact(f"{reading} hand {cell} {name}", str(a), b, path)
            gate = read(f"results/t719/gate_{reading}_{cell}.json")["fresh"]
            old = read(f"results/t690/gate_{reading}_{cell}.json")["fresh"]
            score = read(f"results/t690/score_{reading}_{cell}.json")["item2"]
            same = sum(a["unplanted"][k] == b["unplanted"][k] for a, b in zip(gate, old) for k in keys)
            same += sum(theirs["value"][k] == score[k] for k in keys)
            checks.call(f"F831 {reading} hand {cell} values equal to T690's", "84", str(same),
                        "findings.csv:832")
        repro = read("results/t719/repro.json")[reading]
        for lang in "AB":
            checks.exact(f"{reading} pooled {lang} junctions", str(repro[lang]["n"]),
                         exact[f"{reading}|pooled {lang}"]["junctions"], "results/t719/repro.json")
    with open("results/t389/stage1_a.jsonl") as fh:
        log = next(r for r in map(json.loads, fh) if r["item"] == "2" and r["group"] == "voynich")
    repro = read("results/t719/repro.json")["ZL3b"]
    for lang in "AB":
        for k in keys:
            checks.call(f"F831 ZL3b pooled {lang} {k} equals T389's log", str(log["res"][lang][k]),
                        str(repro[lang][k]), "findings.csv:832")
    for reading in ("ZL3b", "IT2a"):
        for lang in "AB":
            for half in ("mi", "same"):
                c = read(f"results/t719/calib_{reading}_{lang}_{half}.json")
                checks.bound(f"F831 {reading} {lang} {half} T719's own offset within 4%", "off target",
                             c["planted_mean"] - c["target"], 0.04 * abs(c["target"]), "findings.csv:832")
    with open("results/t719/order.txt") as fh:
        first = fh.readline().split()[0]
    with open("results/t719/plan.md", "rb") as fh:
        checks.call("F831 plan.md matches the hash listed before the gates", first,
                    hashlib.sha256(fh.read()).hexdigest(), "results/t719/order.txt:1")


def main():
    phase, out = sys.argv[1], sys.argv[2]
    exact = load(phase, "exact")
    boot = load(phase, "boot")
    hands = {(r, c): hand(phase, r, c) for r in ("ZL3b", "IT2a") for c in CELLS}
    calls = {}
    for (reading, cell), h in hands.items():
        g = h["gates"]
        t = {"mi": g["mi"]["count"] >= 16, "same": g["same"]["count"] >= 16}
        p = {"mi": h["mz"][0] > g["mi"]["bar"], "same": h["sz"][0] < g["same"]["bar"]}
        t["item"], p["item"] = t["mi"] and t["same"], p["mi"] and p["same"]
        calls[reading, cell] = (t, p)
    checks = Checks()
    files(checks, exact)
    reading, half, table = None, None, None
    with open(MD) as fh:
        lines = fh.read().split("\n")
    for number, line in enumerate(lines, 1):
        where = f"{MD}:{number}"
        if line.startswith("## "):
            reading = line[3:]
        elif line.startswith("### "):
            half = {"MI h": "mi", "Same": "same", "Item": "item"}[line[4:8]]
            table = "hand"
            theirs = re.search(r"\*\*(.*?)\*\*", line).group(1)
            mine = shared({c: calls[reading, c][1][half] for c in "123"},
                          {c: calls[reading, c][0][half] for c in "123"})
            checks.call(f"{reading} {half} verdict", theirs, mine, where)
        elif line.startswith("Calibration"):
            lang = re.search(r"pooled (\w):", line).group(1)
            data = load(phase, f"pooled_{reading}_{lang}")
            found = re.findall(r"planted (?:MI|same) z (-?[\d.]+) \(target (-?[\d.]+)", line)
            for name, k, (planted, target) in zip(("mi", "same"), (0, 1), found):
                cal = data["calibration"][name]
                sd = mean_sd([r[k] for r in data["bases"]])[1] / math.sqrt(len(data["bases"]))
                psd = mean_sd([r[k + 2] for r in data["bases"]])[1] / math.sqrt(len(data["bases"]))
                base = f"{reading} calibration {lang} {name}"
                checks.drawn(base + " planted", planted, cal["planted"], psd, where)
                checks.drawn(base + " target", target, cal["target"], sd / 2, where)
                off = cal["planted"] - cal["target"]
                for label, share in (("10% rule", 0.10), ("F831 within 4%", 0.04)):
                    checks.bound(f"{base} {label}", "off target", off,
                                 share * abs(cal["target"]) + 3 * cal["se"], where)
        elif line.startswith("| Hand | Pages"):
            table = "pages"
        elif line.startswith("| Difference"):
            table = "diff"
        elif line.startswith("|") and not line.startswith(("| Hand", "|---")):
            f = [x.strip() for x in line.strip("|").split("|")]
            if table == "hand":
                cell = f[0].split()[0]
                h, (t, p) = hands[reading, cell], calls[reading, cell]
                base = f"{reading} hand {cell} {half}"
                checks.exact(base + " lines", f[1], exact[f"{reading}|{cell}"]["lines"], where)
                halves = ("mi", "same") if half == "item" else (half,)
                for name, count in zip(halves, f[2].split(" / ")):
                    g = h["gates"][name]
                    checks.drawn(f"{base} {name} plant found", count, g["count"], g["count_se"], where)
                for name, bar in zip(halves, re.findall(r"[<>] (-?[\d.]+)", f[4])):
                    g = h["gates"][name]
                    checks.drawn(f"{base} {name} bar", bar, g["bar"], g["bar_se"], where)
                checks.call(base + " gate", f[3], "testable" if t[half] else "untestable", where)
                checks.call(base + " present", f[6], "yes" if p[half] else "no", where)
                if f[5]:
                    checks.drawn(base + " value", f[5], *h["mz" if half == "mi" else "sz"], where)
                checks.drawn(base + " MI z", f[7], *h["mz"], where)
                checks.drawn(base + " screen O/E", f[8], *h["oe"], where)
                checks.drawn(base + " same z", f[9], *h["sz"], where)
            elif table == "pages":
                e = exact[f"{reading}|{f[0]}"]
                for name, theirs, key in (("pages", f[1], "pages"), ("O", f[2], "O"),
                                          ("exact E", f[3], "E"), ("exact O/E", f[4], "OE")):
                    checks.exact(f"{reading} hand {f[0]} {name}", theirs, e[key], where)
            else:
                key = {"3 minus 1": "3-1", "3 minus 2": "3-2", "3 minus 1 and 2 pooled": "3-12"}[f[0]]
                b = boot[reading][key]
                base = f"{reading} bootstrap {key}"
                checks.exact(base + " observed", f[1], b["observed"], where)
                widen = math.sqrt(1 + 1 / 40)
                for name, theirs, (mean, sd) in zip(("low", "high", "draws above 0"),
                                                    f[2].split(" to ") + [f[3].rstrip("%")],
                                                    b["draws"]):
                    checks.drawn(f"{base} {name}", theirs, mean, sd * widen, where)
    where = "findings.csv:832"
    for lang, values in (("A", ("33.30", "-6.79", "0.734")), ("B", ("102.24", "-6.76", "0.800"))):
        data = load(phase, f"pooled_ZL3b_{lang}")
        for i, (name, theirs) in enumerate(zip(("MI z", "same z", "screen O/E"), values)):
            mean, sd = mean_sd([b[i] for b in data["real"]])
            checks.drawn(f"ZL3b pooled {lang} {name}", theirs, mean,
                         sd * math.sqrt(1 + 1 / BLOCKS), "results/t719/plan.md")
    for lang, values in (("A", ("29.78", "-5.31")), ("B", ("102.05", "-4.38"))):
        data = load(phase, f"pooled_IT2a_{lang}")
        for i, (name, theirs) in enumerate(zip(("MI z", "same z"), values)):
            mean, sd = mean_sd([b[i] for b in data["real"]])
            checks.drawn(f"IT2a pooled {lang} {name}", theirs, mean,
                         sd * math.sqrt(1 + 1 / BLOCKS), "results/t719/plan.md")
    z = {(r, c): hands[r, c] for r, c in hands}
    for cell, mi, same, oe, count in (("1", "31.9", "-7.1", "0.72", "20"),
                                      ("2", "65.7", "-6.5", "0.74", "17"),
                                      ("3", "71.6", "-4.3", "0.83", "17")):
        h = z["ZL3b", cell]
        checks.drawn(f"F831 ZL3b hand {cell} MI z", mi, *h["mz"], where)
        checks.drawn(f"F831 ZL3b hand {cell} same z", same, *h["sz"], where)
        checks.drawn(f"F831 ZL3b hand {cell} O/E", oe, *h["oe"], where)
        for name, theirs in (("mi", "20"), ("same", count)):
            g = h["gates"][name]
            checks.drawn(f"F831 ZL3b hand {cell} {name} plant found", theirs, g["count"],
                         g["count_se"], where)
    for cell, same, oe, count in (("1", "-5.5", "0.77", "19"), ("2", "-4.9", "0.81", "9"),
                                  ("3", "-1.3", "0.94", "15")):
        h = z["IT2a", cell]
        g = h["gates"]["same"]
        checks.drawn(f"F831 IT2a hand {cell} same z", same, *h["sz"], where)
        checks.drawn(f"F831 IT2a hand {cell} O/E", oe, *h["oe"], where)
        checks.drawn(f"F831 IT2a hand {cell} same plant found", count, g["count"], g["count_se"], where)
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "t719", "recount", "tolerance", "pass", "where"])
        w.writerows(checks.rows)
    bad = [r for r in checks.rows if r[4] == "no"]
    print(f"{len(checks.rows)} checks, {len(bad)} failed; {BASES} bases, {BLOCKS} blocks")
    for r in bad:
        print(",".join(r))


if __name__ == "__main__":
    main()
